import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = 'peertube_remote_runner'


class TimerTests(unittest.TestCase):
    def run_start(self, runners, *, collect_status=0, timer_status=0):
        with tempfile.TemporaryDirectory() as temp:
            web = Path(temp) / 'web'
            web.mkdir()
            (web / 'runners.json').write_text(
                json.dumps({'runners': [{'id': runner} for runner in runners]})
            )
            return subprocess.run(
                [
                    'bash',
                    '-c',
                    '''source "$1"
app=peertube_runner_monitor
install_dir="$2"
collect_status="$3"
timer_status="$4"
ynh_systemctl() { printf 'collect %s\\n' "$*"; return "$collect_status"; }
ynh_print_warn() { printf 'warning\\n'; }
systemctl() { printf 'systemctl %s\\n' "$*"; return "$timer_status"; }
prm_start_timers''',
                    'test',
                    str(ROOT / 'scripts/_common.sh'),
                    temp,
                    str(collect_status),
                    str(timer_status),
                ],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_no_runner(self):
        result = self.run_start([])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')

    def test_collect_failure_still_enables_timer(self):
        result = self.run_start([RUNNER], collect_status=1)
        self.assertEqual(result.returncode, 0)
        self.assertIn('warning', result.stdout)
        self.assertIn(f'enable --now peertube_runner_monitor@{RUNNER}.timer', result.stdout)

    def test_timer_failure_is_not_ignored(self):
        result = self.run_start([RUNNER, RUNNER + '__2'], timer_status=1)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(RUNNER + '__2', result.stdout)

    def test_invalid_runner_does_not_invoke_systemd(self):
        result = self.run_start(['nginx'])
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
