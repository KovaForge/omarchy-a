"""tools/ipad-deploy against a pretend tablet: an ssh that runs the commands here, in a temporary root."""
import io
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import time
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/ipad-deploy'

# The tablet's paths move under $TABLET. With $TABLET/drop present, the command
# that runs pacman keeps going but the connection reports that it was lost.
SSH = r'''#!/bin/bash
while [[ $1 == -* ]]; do [[ $1 == -o ]] && shift; shift; done
shift
cmd=$*
cmd=${cmd//$TABLET/}
for path in /run/ipad-deploy.lock /var/tmp /var/log /var/lib/pacman /var/cache/pacman /sys/class/power_supply; do
  cmd=${cmd//$path/$TABLET$path}
done
if [[ -e $TABLET/drop && $cmd == *omarchy-update-pacman* ]]; then
  PATH="$TABLET/bin:$PATH" setsid bash -c "sleep 1; $cmd" </dev/null >/dev/null 2>&1 &
  exit 255
fi
PATH="$TABLET/bin:$PATH" exec bash -c "$cmd"
'''

# Installed packages are files named for the package, holding its version.
PACMAN = r'''#!/bin/bash
db=$TABLET/installed
case $1 in
  -Qp) exec /usr/bin/pacman -Qp "$2" ;;
  -Q) [[ -f $db/$2 ]] && echo "$2 $(cat "$db/$2")" ;;
  -U) for f in "${@:3}"; do read -r n v <<<"$(/usr/bin/pacman -Qp "$f")"; echo "$v" > "$db/$n"; done
      echo "installed ${#@}"; echo "-U ${*:3}" >> "$TABLET/transactions" ;;
  -R) for n in "${@:3}"; do rm "$db/$n"; done; echo "-R ${*:3}" >> "$TABLET/transactions" ;;
  *) exit 1 ;;
esac
'''


def package(directory, name, version):
    path = directory / f'{name}-{version}-any.pkg.tar.xz'
    info = f'pkgname = {name}\npkgver = {version}\narch = any\n'.encode()
    with tarfile.open(path, 'w:xz') as tar:
        entry = tarfile.TarInfo('.PKGINFO')
        entry.size = len(info)
        tar.addfile(entry, io.BytesIO(info))
    return str(path)


@unittest.skipUnless(Path('/usr/bin/pacman').exists(), 'needs pacman to read package files')
class IpadDeploy(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.tablet = self.root / 'tablet'
        for directory in ('bin', 'installed', 'run', 'var/tmp', 'var/log', 'var/lib/pacman',
                          'var/cache/pacman/pkg', '../pc', 'sys/class/power_supply/battery'):
            (self.tablet / directory).mkdir(parents=True)
        (self.tablet / 'sys/class/power_supply/battery/type').write_text('Battery\n')
        (self.tablet / 'sys/class/power_supply/battery/capacity').write_text('90\n')
        for name, text in (('ssh', SSH), ('pgrep', '#!/bin/sh\nexit 1\n'), ('pacman', PACMAN),
                           ('omarchy-update-pacman', '#!/bin/sh\nexec pacman "$@"\n')):
            # ssh is the PC's; the rest is on the tablet.
            path = self.root / 'pc' / name if name == 'ssh' else self.tablet / 'bin' / name
            path.write_text(text)
            path.chmod(0o755)
        self.files = self.root / 'files'
        self.files.mkdir()
        self.old = {name: package(self.files, name, '1-1') for name in ('omarchy-a', 'firefox')}
        self.new = package(self.files, 'omarchy-a', '2-1')
        self.chrome = package(self.files, 'chrome', '1-1')
        for name in self.old:
            (self.tablet / 'installed' / name).write_text('1-1\n')
        self.deploy('--keep', self.old['omarchy-a'])

    def deploy(self, *args, code=0):
        env = {**os.environ, 'PATH': f"{self.root / 'pc'}:{os.environ['PATH']}", 'TABLET': str(self.tablet),
               'IPAD_DEPLOY_STATE': str(self.root / 'state')}
        result = subprocess.run(['bash', str(SCRIPT), *args], text=True, capture_output=True, env=env, timeout=60)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def installed(self):
        return {path.name: path.read_text().strip() for path in (self.tablet / 'installed').iterdir()}

    def test_install_writes_to_a_log_and_says_what_restarted(self):
        out = self.deploy(self.new, self.chrome)
        self.assertIn('omarchy-powerd and omarchy-powerprofilesd were restarted', out)
        self.assertNotIn('Nothing was reloaded', out)
        self.assertIn('installed', (self.tablet / 'var/log/ipad-deploy.log').read_text())
        self.assertFalse((self.tablet / 'run/ipad-deploy.lock').exists())
        self.assertIn('Nothing was reloaded or restarted', self.deploy(package(self.files, 'other', '1-1')))

    def test_undo_puts_removed_packages_back_in_the_same_step(self):
        self.deploy(self.new, self.chrome)
        (self.tablet / 'installed/firefox').unlink()
        (self.tablet / 'transactions').unlink()
        self.deploy('--undo', self.old['firefox'])
        self.assertEqual(self.installed(), {'omarchy-a': '1-1', 'firefox': '1-1'})
        first, second = (self.tablet / 'transactions').read_text().splitlines()
        self.assertTrue(first.startswith('-U ') and 'omarchy-a-1-1' in first and 'firefox-1-1' in first, first)
        self.assertEqual(second, '-R chrome')

    def test_keep_takes_an_installed_package_from_the_cache(self):
        shutil.copy(self.old['firefox'], self.tablet / 'var/cache/pacman/pkg')
        self.deploy('--keep', 'firefox')
        self.assertTrue((self.root / 'state/kept' / Path(self.old['firefox']).name).is_file())

    def test_a_lost_connection_does_not_stop_the_install(self):
        (self.tablet / 'drop').touch()
        out = self.deploy(self.new, code=1)
        self.assertIn('connection lost', out)
        # The lock stays until the tablet's own shell is done with it.
        self.assertTrue((self.tablet / 'run/ipad-deploy.lock').exists())
        for _ in range(100):
            if not (self.tablet / 'run/ipad-deploy.lock').exists():
                break
            time.sleep(0.1)
        self.assertFalse((self.tablet / 'run/ipad-deploy.lock').exists())
        self.assertEqual(self.installed()['omarchy-a'], '2-1')


if __name__ == '__main__':
    unittest.main()
