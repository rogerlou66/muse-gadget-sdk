"""Exercise wraparound and second-hold timing in the gesture recognizer."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ButtonGestures(unittest.TestCase):
    def test_wrap_and_second_hold_timing(self):
        code = r'''
#include <assert.h>
#include "muse_button_gestures.h"
int main(void) {
 /* Pending gestures work across uint32 millisecond wrap and same-poll edges. */
 muse_button_gestures_t s={0};
 assert(muse_button_gestures_step(&s,true,true,UINT32_MAX-100)==0);
 assert(muse_button_gestures_step(&s,false,false,248)==0);
 assert(muse_button_gestures_step(&s,false,false,249)==MUSE_GESTURE_SINGLE);
 /* Holding the second tap replaces the double with a long gesture. */
 s=(muse_button_gestures_t){0}; muse_button_gestures_step(&s,true,true,0);
 muse_button_gestures_step(&s,true,false,200);
 assert(muse_button_gestures_step(&s,false,false,1200)==MUSE_GESTURE_LONG);
 assert(muse_button_gestures_step(&s,false,true,1250)==0);
 assert(muse_button_gestures_step(&s,false,false,1700)==0);
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            c, exe = Path(tmp) / 'test.c', Path(tmp) / 'test'
            c.write_text(code)
            subprocess.run(['cc', '-std=c11', '-I', str(ROOT / 'components/muse'), str(c), '-o', str(exe)], check=True, capture_output=True)
            subprocess.run([str(exe)], check=True, capture_output=True)
