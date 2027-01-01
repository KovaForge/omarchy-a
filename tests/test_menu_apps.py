"""Apps in the Omarchy menu opens the list of apps; Super and Home go home.

Runs the menu's own model and functions, and the shell's, under node.
"""
import json
from pathlib import Path
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET

DESKTOP = Path(__file__).resolve().parents[1] / 'desktop/shell'
MENU = DESKTOP / 'default/omarchy/omarchy-menu.jsonc'
MENU_QML = (DESKTOP / 'shell/plugins/menu/Menu.qml').read_text()
SHELL_QML = (DESKTOP / 'shell/shell.qml').read_text()


def body(source, start):
    """The braced body that opens after START, which SOURCE holds once."""
    if source.count(start) != 1:
        raise AssertionError('%r is there %d times' % (start, source.count(start)))
    first = end = source.index('{', source.index(start) + len(start)) + 1
    depth = 1
    while depth:
        depth += {'{': 1, '}': -1}.get(source[end], 0)
        end += 1
    return source[first:end - 1]


def node(script, *args):
    result = subprocess.run(['node', '-e', script, *map(str, args)], capture_output=True,
                            text=True, timeout=20)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


# The menu with two installed apps; what it does is written to `did`.
OPEN = '''
const Model = require(process.argv[1]), fs = require('fs');
const MenuModel = Model;
const user = process.argv[3] || '';
const merged = Model.mergeMenuSources(Model.keepMenuRows([], fs.readFileSync(process.argv[2], 'utf8'), true),
                                      Model.parseMenuJsonc(user));
const did = [];
const root = { items: merged.items, itemOrder: merged.itemOrder, providers: {}, providersLoaded: {},
  opened: false, appLibrary: {
    sortedEntries: () => [{ entry: { id: 'calculator' } }, { entry: { id: 'settings' } }],
    entrySubtext: () => '', entryName: (entry) => entry.id },
  item: (id) => Model.item(root.items, id),
  resolveRoute: (id) => Model.resolveRoute(root.items, root.itemOrder, id),
  cancel: () => did.push('close'), runAction: (action) => did.push('run ' + action),
  rebuildDisplay() {}, mergeAppRows() { MERGE },
  startProviderForMenu(id) { START }, loadProviderForMenu(id) { LOAD },
  openExistingMenu(id) { did.push('open ' + id); root.loadProviderForMenu(id) } };
function openRoute(initialMenu) { ROUTE }
// A tap on the row of the root menu, or the menu opened by one of its names.
Object.assign(root, { rowSelectable: () => true, altVariantFor: () => null,
  setActiveMenu: (id) => root.openExistingMenu(id),
  applySelected: (id, action) => { root.cancel(); root.runAction(action) } });
const displayModel = { get: () => ({ itemId: 'apps', kind: root.item('apps').kind, target: '',
                                     action: root.item('apps').action }) };
function activateIndex(index, fromPointer) { TAP }
if (process.argv[4] === 'tap') activateIndex(0, true); else openRoute(process.argv[4]);
const apps = root.item('apps');
console.log(JSON.stringify({ did, kind: apps.kind, label: apps.label,
  shown: Model.isVisible(root.items, root.itemOrder, {}, apps),
  rows: root.itemOrder.filter((id) => root.item(id).parent === 'apps') }));
'''


@unittest.skipUnless(shutil.which('node'), 'node is required to run the QML JavaScript')
class MenuAppsTests(unittest.TestCase):
    def open(self, name, user=''):
        script = OPEN
        for mark, start in (('MERGE', 'function mergeAppRows()'),
                            ('START', 'function startProviderForMenu(id)'),
                            ('LOAD', 'function loadProviderForMenu(id)'),
                            ('TAP', 'function activateIndex(index, fromPointer)'),
                            ('ROUTE', 'function openRoute(initialMenu)')):
            script = script.replace('{ %s }' % mark, '{ %s }' % body(MENU_QML, start))
        return node(script, DESKTOP / 'shell/plugins/menu/MenuModel.js', MENU, user, name)

    def assert_lists_apps(self, result):
        self.assertEqual(result, {'did': ['open apps'], 'kind': 'menu', 'label': 'Apps', 'shown': True,
                                  'rows': ['apps.calculator', 'apps.settings']})

    def test_apps_opens_the_list(self):
        for name in ('tap', 'apps', 'app', 'applications'):
            with self.subTest(name):
                self.assert_lists_apps(self.open(name))

    def test_an_override_without_the_action_changes_nothing(self):
        # The file that stood in for this patch until the build that has it.
        self.assert_lists_apps(self.open('apps', '{"apps": {"icon":"x","label":"Apps",'
                                                 '"aliases":["app","applications"],"provider":"apps"}}'))

    def test_the_old_action_closed_the_menu(self):
        # Keeps this harness honest: with the action back, no list opens.
        for name in ('tap', 'apps'):
            with self.subTest(name):
                result = self.open(name, '{"apps": {"label":"Apps","provider":"apps",'
                                         '"action":"omarchy-shell omarchy.dock apps"}}')
                self.assertEqual(result['did'], ['close', 'run omarchy-shell omarchy.dock apps'])
                self.assertEqual((result['kind'], result['rows']), ('action', []))


class GoHomeTests(unittest.TestCase):
    def ran(self, script):
        return node('const ran = []; const Quickshell = { execDetached: (args) => ran.push(args.join(" ")) };'
                    'const IpcRegistry = { call: (target, method) => ran.push(target + "." + method) };'
                    + script + ';console.log(JSON.stringify(ran));')

    @unittest.skipUnless(shutil.which('node'), 'node is required to run the QML JavaScript')
    def test_super_goes_home(self):
        keys = ET.fromstring((DESKTOP / 'labwc-rc.xml').read_bytes())
        for key in ('Super_L', 'Super_R'):
            actions = keys.findall("./keyboard/keybind[@key='%s']/action" % key)
            self.assertEqual([a.get('command') for a in actions], ['omarchy-shell omarchy.dock apps'])
        dock = body(SHELL_QML, 'target: "omarchy.dock"\n    function apps(): void')
        self.assertEqual(self.ran(dock), ['labwc --home'])

    @unittest.skipUnless(shutil.which('node'), 'node is required to run the QML JavaScript')
    def test_the_home_button_goes_home(self):
        # It has its own way there: omarchy-home-button, then the shell's home().
        self.assertIn('/bin/omarchy-shell" shell home ',
                      (DESKTOP / 'bin/omarchy-home-button').read_text())
        timer = SHELL_QML[SHELL_QML.index('id: homePress\n'):]
        pressed = body(timer[:timer.index('ShellIpc {')], 'onTriggered:')
        self.assertEqual(self.ran('const shell = { homeLocked: () => false }; let dismissedCenter = false, stamp = 1;'
                                  '(() => { %s })()' % pressed),
                         ['omarchy.home.homePage', 'labwc --home'])


if __name__ == '__main__':
    unittest.main()
