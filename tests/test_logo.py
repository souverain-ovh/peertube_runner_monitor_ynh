import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LogoTests(unittest.TestCase):
    def test_packaged_logo_is_png(self):
        logo = ROOT / 'doc/monitor-logo.png'
        self.assertTrue(logo.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))

    def test_no_private_logo_registration(self):
        for name in ('_common.sh', 'install', 'upgrade', 'restore'):
            with self.subTest(script=name):
                script = (ROOT / 'scripts' / name).read_text()
                self.assertNotIn('prm_register_logo', script)
                self.assertNotIn('yunohost tools shell', script)
