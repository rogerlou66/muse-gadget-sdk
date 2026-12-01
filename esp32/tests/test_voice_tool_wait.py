"""Long tool work must not hit the ordinary one-minute voice-reply timeout."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

class VoiceToolWait(unittest.TestCase):
    def test_busy_progress_completion_and_hard_cap(self):
        source=(ROOT/'components/muse/muse_chat_session.cpp').read_text()
        constants=source[source.index('#define MIC_RATE'):source.index('/* ---- Voice task')]
        types=source[source.index('enum phase_t'):source.index('/* 10 KB')]
        check=source[source.index('static void check_turn('):source.index('/* ---- Inbound dispatch')]
        code='''
#include <cassert>
#include <cstdint>
#include <cstring>
#include "minimp3.h"
#include "muse_chat_priv.h"
#define ESP_LOGI(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
''' + constants + types + '''
static turn_t s_turn;
static int64_t clock_us;
static int failed,finished;
static bool complete;
static int64_t now_us() {return clock_us;}
static void on_dictation_end(bool) {}
static const char *failure;
static void turn_fail(const char *why) {failed++;failure=why;}
static void turn_done(bool ok) {finished++;complete=ok;}
static bool s_incoming_used;
static int detached, pending;
static void turn_detach() {detached++;}
static void pending_arm() {pending++;}
static void log_marks() {}
''' + check + '''
static void begin() {s_turn={};s_turn.phase=P_WAIT_REPLY;failed=finished=0;complete=false;failure=nullptr;}
int main() {
    begin();clock_us=61*1000000LL;check_turn();assert(failed==1);
    begin();clock_us=TURN_CAP_US+1;check_turn();
    assert(failed==1&&!finished&&!strcmp(failure,"NO REPLY FROM MUSE"));
    begin();s_turn.nmsgs=1;clock_us=TURN_CAP_US+1;check_turn();
    assert(!failed&&finished==1&&!complete);
    begin();s_turn.agent_busy=true;clock_us=120*1000000LL;
    check_turn();assert(!failed&&!finished&&!detached);
    s_incoming_used=true;s_turn.acked=true;check_turn();
    assert(detached==1&&!failed&&!finished);
    begin();s_turn.agent_busy=true;clock_us=TURN_CAP_US+1;check_turn();
    assert(failed==1&&!finished);
    begin();clock_us=120*1000000LL;s_turn.nmsgs=1;s_turn.msgs[0].done=true;s_turn.msgs[0].tts=TTS_FINISHED;
    s_turn.last_event_us=clock_us-SETTLE_US;s_turn.detached=true;
    check_turn();assert(finished==1&&complete&&pending==1);
    begin();s_turn.text=true;s_turn.agent_busy=true;
    clock_us=240*1000000LL;check_turn();assert(!failed&&!finished);
}
'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'wait.cpp').write_text(code)
            subprocess.run(['c++','-std=c++17','-I'+str(ROOT/'components/muse'),
                '-I'+str(ROOT/'components/minimp3/include'),str(p/'wait.cpp'),'-o',str(p/'wait')],check=True)
            subprocess.run([str(p/'wait')],check=True)
