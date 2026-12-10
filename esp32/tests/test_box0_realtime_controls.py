"""Run BOX0's actual gesture handler with realtime enabled, not its note latch."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_sanitizers import sanitizer_flags  # noqa: E402




ROOT = Path(__file__).resolve().parents[1]


class Box0RealtimeControls(unittest.TestCase):
    def test_only_fresh_physical_second_press_opens_menu(self):
        src = (ROOT / 'components/muse/muse_input.c').read_text()
        src = (ROOT/'components/muse/muse_voice.c').read_text()
        start = src.index('static bool box0_open_menu_on_double_tap(')
        body = src[start:src.index('\n}\n', start)+3]
        code = r'''
#include <assert.h>
#include <stdbool.h>
#define pdTRUE 1
#define pdMS_TO_TICKS(ms) (ms)
enum { MUSE_PTT_DOWN=1, MUSE_MENU_DOWN=2 };
typedef struct { int type, epoch, mark; bool synthetic; } muse_input_event_t;
static int s_queue, s_press_input_epoch=10, queued, opened, cleared;
static muse_input_event_t edge;
static int xQueuePeek(int q, muse_input_event_t *e, int wait) {
    assert(wait==350); *e=edge; return queued;
}
static int xQueueReceive(int q,muse_input_event_t *e,int wait) {
    assert(queued && wait==0); *e=edge; queued=0; return 1;
}
static bool ev_synthetic(muse_input_event_t *e) {return e->synthetic;}
static void muse_input_clear_call_pending(int mark) {assert(mark==31); cleared++;}
static void muse_menu_key(int key) {assert(key==MUSE_MENU_DOWN);opened++;}
''' + body + r'''
int main(void) {
    assert(!box0_open_menu_on_double_tap());
    queued=1; edge=(muse_input_event_t){MUSE_PTT_DOWN,9,31,false};
    assert(!box0_open_menu_on_double_tap() && queued);
    edge.epoch=10;edge.synthetic=true;
    assert(!box0_open_menu_on_double_tap() && queued);
    edge.synthetic=false;edge.type=0;
    assert(!box0_open_menu_on_double_tap() && queued);
    edge.type=MUSE_PTT_DOWN;
    assert(box0_open_menu_on_double_tap() && !queued && opened==1 && cleared==1);
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'controls.c').write_text(code)
            result = subprocess.run(['cc', '-std=c11', *sanitizer_flags(),
                '-I' + str(ROOT / 'components/muse'), str(p / 'controls.c'), '-o', str(p / 'controls')],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            result = subprocess.run([str(p / 'controls')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
