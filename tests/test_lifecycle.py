import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ('install', 'upgrade', 'backup', 'restore', 'remove', 'change_url')


class LifecycleTests(unittest.TestCase):
    def run_loader(self, name, *, common_present):
        expected = (
            'source ../settings/scripts/_common.sh || exit 1'
            if name in ('backup', 'restore')
            else 'source ./_common.sh || exit 1'
        )
        lines = (ROOT / 'scripts' / name).read_text().splitlines()
        loaders = [line for line in lines if line.startswith('source ') and '_common.sh' in line]
        self.assertEqual(loaders, [expected])

        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            scripts = base / 'settings' / 'scripts'
            scripts.mkdir(parents=True)
            backup = base / 'backup'
            backup.mkdir()

            if common_present:
                shutil.copyfile(ROOT / 'scripts' / '_common.sh', scripts / '_common.sh')

            cwd = backup if name in ('backup', 'restore') else scripts
            probe = scripts / name
            command = 'declare -F prm_assert_paths >/dev/null\n' if common_present else 'exit 0\n'
            probe.write_text(loaders[0] + '\n' + command)

            return subprocess.run(['bash', str(probe)], cwd=cwd, capture_output=True, check=False)

    def test_common_loader_in_yunohost_context(self):
        for name in SCRIPTS:
            with self.subTest(script=name):
                result = self.run_loader(name, common_present=True)
                self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_missing_common_stops_script(self):
        for name in SCRIPTS:
            with self.subTest(script=name):
                result = self.run_loader(name, common_present=False)
                self.assertNotEqual(result.returncode, 0)
