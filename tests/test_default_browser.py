"""Which browser the tablet starts (OAIP002), and what our package recipe depends on."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
LAUNCH = PROJECT / 'desktop/shell/bin/omarchy-launch-browser'
RECIPE = PROJECT / 'packaging/kovaforge/arch/PKGBUILD'


class LaunchBrowser(unittest.TestCase):
    def started(self, installed, *arguments):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            # uwsm-app -a NAME -- COMMAND: print the command it would start.
            (path / 'uwsm-app').write_text('#!/bin/sh\nshift 3\necho "$@"\n')
            (path / 'uwsm-app').chmod(0o755)
            for name in installed:
                (path / name).write_text('#!/bin/sh\n')
                (path / name).chmod(0o755)
            return subprocess.run(['/bin/bash', str(LAUNCH), *arguments], env={**os.environ, 'PATH': tmp},
                                  text=True, capture_output=True, timeout=10, check=True).stdout.split()

    def test_chrome_first_with_its_private_flag(self):
        self.assertEqual(self.started(['google-chrome-stable', 'firefox'], '--private', 'https://example.org'),
                         ['google-chrome-stable', '--incognito', 'https://example.org'])

    def test_firefox_where_chrome_is_not_installed(self):
        self.assertEqual(self.started(['firefox'], '--private'), ['firefox', '--private-window'])


class Recipe(unittest.TestCase):
    def depends(self, architecture):
        script = f'source "$1"; printf "%s\\n" "${{depends[@]}}" "${{depends_{architecture}[@]}}"'
        return subprocess.run(['bash', '-c', script, '_', str(RECIPE)], text=True, capture_output=True,
                              timeout=10, check=True).stdout.split()

    def test_64_bit_takes_chrome_and_not_firefox(self):
        depends = self.depends('aarch64')
        self.assertIn('google-chrome', depends)
        self.assertNotIn('firefox', depends)
        self.assertNotIn('omafox', depends)

    def test_armv7_keeps_firefox(self):
        depends = self.depends('armv7h')
        self.assertIn('firefox', depends)
        self.assertIn('omafox', depends)
        self.assertNotIn('google-chrome', depends)


class Notifications(unittest.TestCase):
    def test_a_click_finds_a_chrome_window(self):
        qml = (PROJECT / 'desktop/shell/shell/plugins/notifications/Service.qml').read_text()
        classes = re.search(r'browserClasses: /(.+)/\n', qml).group(1)
        for name in ('google-chrome', 'chromium', 'firefox'):
            self.assertRegex(name, classes)


if __name__ == '__main__':
    unittest.main()
