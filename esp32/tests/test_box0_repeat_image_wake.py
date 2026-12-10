"""Repeat remote image draws wake a reused image buffer; size is known at boot."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_sanitizers import sanitizer_flags  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class RepeatImageWake(unittest.TestCase):
    def test_production_image_size_and_repeated_draw(self):
        source = (ROOT / 'components/muse/muse_ui.c').read_text()
        functions = []
        for name in ('muse_ui_image_size', 'muse_ui_image_draw'):
            start = source.index('bool ' + name + '(')
            functions.append(source[start:source.index('\n}\n', start)+3])
        code = r'''
#include <assert.h>
#include <stdatomic.h>
static atomic_uint s_image_hide_ms;
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#define CONFIG_MUSE_WATCHER_CAMERA 0
#define MALLOC_CAP_SPIRAM 1
#define portMAX_DELAY 0
#define LV_MIN(a,b) ((a)<(b)?(a):(b))
#define LV_MAX(a,b) ((a)>(b)?(a):(b))
static bool s_ready, asleep=true, s_image_dirty;
static int s_w=4, s_h=4, pokes, allocations;
static size_t psram=1;
static uint16_t *s_image_buf;
static void *s_image_mutex;
typedef struct { int x1,y1,x2,y2; } lv_area_t;
static lv_area_t s_image_area;
typedef struct { int width,height; } board_t;
static board_t board={240,240}, *muse_board=&board;
static size_t heap_caps_get_total_size(int c) { (void)c; return psram; }
static void *heap_caps_calloc(size_t n,size_t size,int c) { (void)c; allocations++; return calloc(n,size); }
static void xSemaphoreTake(void *m,int t) { (void)m;(void)t; }
static void xSemaphoreGive(void *m) { (void)m; }
static void muse_state_set_asleep(bool v) { asleep=v; }
static void muse_state_poke(void) { pokes++; }
''' + '\n'.join(functions) + r'''
int main(void) {
    int w=0,h=0;
    assert(muse_ui_image_size(&w,&h) && w==240 && h==240);
    muse_board=NULL; assert(!muse_ui_image_size(&w,&h)); muse_board=&board;
    psram=0; assert(!muse_ui_image_size(&w,&h)); psram=1;
    const uint8_t red[]={0xf8,0};
    assert(!muse_ui_image_draw(0,0,1,1,(const uint16_t *)red));
    s_ready=true;
    assert(muse_ui_image_size(&w,&h) && w==4 && h==4);
    assert(muse_ui_image_draw(0,0,1,1,(const uint16_t *)red));
    assert(!asleep && pokes==1 && allocations==1 && s_image_buf[0]==0xf800);
    asleep=true; s_image_dirty=false;
    assert(muse_ui_image_draw(1,1,1,1,(const uint16_t *)red));
    assert(!asleep && pokes==2 && allocations==1 && s_image_buf[5]==0xf800);
    asleep=true;
    assert(!muse_ui_image_draw(4,0,1,1,(const uint16_t *)red));
    assert(asleep && pokes==2);
    free(s_image_buf);
    return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'image.c').write_text(code)
            r = subprocess.run(['cc', '-std=c11', *sanitizer_flags(),
                str(p/'image.c'), '-o', str(p/'image')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            r = subprocess.run([str(p/'image')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
