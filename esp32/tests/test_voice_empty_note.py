"""BOX0 never falls through from an unavailable BLE hold into the saved Wi-Fi note path."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Box0NotePolicy(unittest.TestCase):
    def test_release_profile_and_no_wifi_note_fallback(self):
        config = (ROOT / 'devices/sdkconfig.muse-atk-dnesp32s3-box0').read_text().splitlines()
        self.assertIn('CONFIG_MUSE_GADGET_BLE_QUEUE=n', config)
        self.assertIn('CONFIG_MUSE_GADGET_BLE_AUDIO=y', config)
        source = (ROOT / 'components/muse/muse_voice.c').read_text()
        dispatch = source[source.index('mg_route_t route = synthetic'):source.index('if (!can_record())')]
        self.assertLess(dispatch.index('mg_turn(route'), dispatch.index('Open Muse app for push-to-talk'))
        self.assertRegex(dispatch, r'(?s)#if CONFIG_MUSE_BOARD_ATK_DNESP32S3_BOX0\s+go_idle\("Open Muse app for push-to-talk"\);.*?continue;\s+#endif\s*$')
