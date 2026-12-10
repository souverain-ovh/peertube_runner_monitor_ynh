import os
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ChangeUrlTests(unittest.TestCase):
    def run_change(self, domain, path, **overrides):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            shutil.copyfile(ROOT / 'scripts/_common.sh', base / '_common.sh')

            helpers = base / 'helpers'
            helpers.write_text(
                'ynh_script_progression() { :; }\n'
                'ynh_config_change_url_nginx() {\n'
                '    printf "%s%s\\n" "$domain" "$path"\n'
                '}\n'
            )

            source = (ROOT / 'scripts/change_url').read_text()
            original = 'source /usr/share/yunohost/helpers'
            self.assertEqual(source.count(original), 1)
            source = source.replace(original, f'source {shlex.quote(str(helpers))}')

            script = base / 'change_url'
            script.write_text(source)

            env = {
                **os.environ,
                'app': 'peertube_runner_monitor',
                'install_dir': '/var/www/peertube_runner_monitor',
                'data_dir': '/var/lib/peertube_runner_monitor',
                'old_domain': 'old.example.org',
                'old_path': '/runner-monitor',
                'new_domain': domain,
                'new_path': path,
                'domain': domain,
                'path': path,
                **overrides,
            }

            return subprocess.run(
                ['bash', str(script)],
                env=env,
                cwd=base,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_change_path(self):
        result = self.run_change('old.example.org', '/monitor')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), 'old.example.org/monitor')

    def test_change_domain(self):
        result = self.run_change('new.example.org', '/runner-monitor')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), 'new.example.org/runner-monitor')

    def test_invalid_paths(self):
        for path in ('/', '/a.b', '/a//b', '/../private', '/a b', 'monitor'):
            with self.subTest(path=path):
                result = self.run_change('new.example.org', path)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')

    def test_invalid_package_identity(self):
        result = self.run_change('new.example.org', '/monitor', app='another_app')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
