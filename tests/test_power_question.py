"""Restart and Power off ask first where Linux only starts again from a computer (OAIP007).

Runs the real power menu and question in Qt, with touch and keys; nothing here can shut anything down.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
SHELL = PROJECT / 'desktop/shell/shell'
STRINGS = json.loads((PROJECT / 'desktop/shell/default/i18n/en/shell.json').read_text())
RUNNER = shutil.which('qmltestrunner') or shutil.which('qmltestrunner', path='/usr/lib/qt6/bin')

# The parts of qs.Commons these files read, without Quickshell.
COMMONS = {
    'Style': '''property int cornerRadius: 0; property int gapsOut: 10
  property int normalBorderWidth: 1; property int focusBorderWidth: 1; property color hoverFill: "#333333"
  property QtObject font: QtObject {
    property string family: "monospace"; property string menuFamily: "monospace"
    property int caption: 11; property int body: 14; property int title: 16; property int heading: 18; property int iconLarge: 24
  }
  property QtObject spacing: QtObject {
    property int panelPadding: 14; property int xs: 4; property int rowPaddingX: 10; property int controlPaddingX: 8
    property int popupRowHeight: 30
  }
  function space(value) { return value }
  function pressedFillFor(foreground, accent) { return "#444444" }''',
    'Color': '''property color foreground: "#ffffff"; property color accent: "#88aaff"
  property color background: "#101315"; property color urgent: "#ff5555"
  property QtObject popups: QtObject { property color background: "#101315"; property color text: "#ffffff"; property color border: "#88aaff" }
  property QtObject menu: QtObject { property color scrim: "#80000000"; property color selectedBackground: "#333333" }''',
    'Border': '''function surfaceSpec(a, b, c, d) { return ({}) }
  function flat(color, width) { return ({}) }''',
    'I18n': 'function t(key) { return (%s)[key] || key }' % json.dumps(
        {key: value for key, value in STRINGS.items() if re.match(r'power\.|common\.', key)}),
    'Util': 'function alpha(color, value) { return color }',
    'PanelGeometry': 'property var panelCompatibles: ["apple,j171", "apple,t8010", "apple,arm-platform"]',
}

CASES = '''
import QtQuick
import QtTest
import Quickshell
import qs.Commons

Item {
  id: screen
  width: 810; height: 1080
  PowerMenu { id: menu; anchors.fill: parent }

  TestCase {
    name: "PowerQuestion"
    when: windowShown

    function init() {
      menu.close()
      Quickshell.ran = []
      PanelGeometry.panelCompatibles = ["apple,j171", "apple,t8010"]
      screen.width = 810; screen.height = 1080
      wait(20)
    }
    // The item that shows TEXT and can be seen.
    function shown(text, from) {
      from = from || menu
      if (!from.visible) return null
      if (from.text === text && from.font !== undefined) return from
      for (var i = 0; i < from.children.length; i++) {
        var found = shown(text, from.children[i])
        if (found) return found
      }
      return null
    }
    function tapAt(x, y) { var t = touchEvent(screen); t.press(0, screen, x, y).commit(); t.release(0, screen, x, y).commit(); wait(20) }
    function tap(text) {
      var item = shown(text)
      verify(item !== null, text)
      var at = item.mapToItem(screen, item.width / 2, item.height / 2)
      tapAt(at.x, at.y)
      return at
    }
    readonly property string words: "You'll need a computer to start Omarchy again."
    function asks() { return shown(words) !== null }
    function settled() { wait(700) }

    function test_power_off_asks_and_goes_data() { return [
      { tag: "off", row: "Power off", button: "Shut Down", command: "omarchy-system shutdown" },
      { tag: "restart", row: "Restart", button: "Restart", command: "omarchy-system reboot" }] }
    function test_power_off_asks_and_goes(data) {
      menu.open(); wait(20)
      tap(data.row)
      verify(asks())
      compare(shown("Log out"), null)
      compare(Quickshell.ran, [])
      settled()
      tap(data.button)
      compare(Quickshell.ran, [data.command])
      verify(!asks())
    }
    function test_cancel_data() { return [
      { tag: "button", go: function() { tap("Cancel") } },
      { tag: "tap outside", go: function() { tapAt(20, 20) } },
      { tag: "Escape", go: function() { keyClick(Qt.Key_Escape) } },
      { tag: "Enter on the first focus", go: function() { keyClick(Qt.Key_Return) } },
      { tag: "Power held again", go: function() { menu.toggle() } }] }
    function test_cancel(data) {
      // The last question was left on its other button.
      menu.ask("shutdown"); keyClick(Qt.Key_Tab); menu.close()
      compare(menu.ask("shutdown"), "ok"); wait(20)
      verify(asks())
      settled()
      data.go()
      wait(20)
      verify(!asks())
      verify(!menu.opened)
      compare(Quickshell.ran, [])
    }
    function test_keys_reach_the_other_button() {
      menu.ask("reboot"); settled()
      keyClick(Qt.Key_Tab); keyClick(Qt.Key_Return)
      compare(Quickshell.ran, ["omarchy-system reboot"])
    }
    function test_a_double_tap_does_not_answer() {
      menu.ask("shutdown"); wait(20)
      tap("Shut Down"); tap("Shut Down")
      compare(Quickshell.ran, [])
      verify(asks())
    }
    function test_lock_and_log_out_do_not_ask_data() { return [
      { tag: "lock", row: "Lock", command: "omarchy-system-lock" }, { tag: "log out", row: "Log out", command: "omarchy-system logout" }] }
    function test_lock_and_log_out_do_not_ask(data) {
      menu.open(); wait(20); tap(data.row)
      compare(Quickshell.ran, [data.command])
      verify(!asks())
    }
    function test_a_board_that_starts_itself_does_not_ask() {
      PanelGeometry.panelCompatibles = ["samsung,n42", "qcom,msm8974"]
      menu.ask("shutdown")
      compare(Quickshell.ran, ["omarchy-system shutdown"])
      verify(!asks())
    }
    function test_only_these_two() {
      compare(menu.ask("firmware; reboot"), "unknown action")
      compare(Quickshell.ran, [])
      verify(!asks())
    }
    function test_fits_a_finger_and_the_screen_data() { return [
      { tag: "iPad upright", w: 810, h: 1080 }, { tag: "iPad on its side", w: 1080, h: 810 },
      { tag: "iPhone", w: 320, h: 568 }] }
    function test_fits_a_finger_and_the_screen(data) {
      screen.width = data.w; screen.height = data.h
      menu.ask("shutdown"); wait(20)
      var names = ["Cancel", "Shut Down"]
      for (var i = 0; i < 2; i++) {
        var button = shown(names[i]).parent
        verify(button.height >= 44 && button.width >= 88)
        var at = button.mapToItem(screen, 0, 0)
        verify(at.x >= 0 && at.y >= 0 && at.x + button.width <= data.w && at.y + button.height <= data.h)
      }
    }
  }
}
'''


@unittest.skipUnless(RUNNER, 'needs Qt 6 qmltestrunner')
class PowerQuestion(unittest.TestCase):
    def test_menu_and_question(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            modules = {name: root / name for name in ('qs/Commons', 'qs/Ui', 'Quickshell')}
            for path in modules.values():
                path.mkdir(parents=True)
            for name, body in COMMONS.items():
                (modules['qs/Commons'] / f'{name}.qml').write_text(f'pragma Singleton\nimport QtQuick\nQtObject {{\n  {body}\n}}\n')
            (modules['qs/Commons'] / 'qmldir').write_text('module qs.Commons\n' + ''.join(
                f'singleton {name} 1.0 {name}.qml\n' for name in COMMONS))
            shutil.copy(SHELL / 'Ui/ConfirmDialog.qml', modules['qs/Ui'])
            (modules['qs/Ui'] / 'BorderSurface.qml').write_text('''import QtQuick
Rectangle {
  property var borderSpec
  property real padding: 0
  readonly property real contentTopInset: padding
  readonly property real contentRightInset: padding
  readonly property real contentBottomInset: padding
  readonly property real contentLeftInset: padding
}
''')
            (modules['qs/Ui'] / 'OverlayWindow.qml').write_text(
                'import QtQuick\nItem { property bool shown: false; visible: shown; anchors.fill: parent }\n')
            (modules['qs/Ui'] / 'qmldir').write_text('module qs.Ui\n' + ''.join(
                f'{name} 1.0 {name}.qml\n' for name in ('BorderSurface', 'ConfirmDialog', 'OverlayWindow')))
            (modules['Quickshell'] / 'Quickshell.qml').write_text(
                'pragma Singleton\nimport QtQuick\nQtObject { property var ran: []\n'
                '  function execDetached(command) { ran = ran.concat([command.join(" ")]) } }\n')
            (modules['Quickshell'] / 'qmldir').write_text('module Quickshell\nsingleton Quickshell 1.0 Quickshell.qml\n')
            shutil.copy(SHELL / 'plugins/home/MenuRow.qml', root)
            source = (SHELL / 'plugins/home/PowerMenu.qml').read_text()
            # Only the layer shell is left out.
            source, count = re.subn(r'import Quickshell\.Wayland\n|    WlrLayershell\.namespace: .*\n', '', source)
            self.assertEqual(count, 2)
            (root / 'PowerMenu.qml').write_text(source)
            (root / 'tst_power.qml').write_text(CASES)
            result = subprocess.run([RUNNER, '-import', tmp, '-input', str(root / 'tst_power.qml')], text=True,
                                    capture_output=True, timeout=120,
                                    env={**os.environ, 'QT_QPA_PLATFORM': 'offscreen'})
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class PowerPlaces(unittest.TestCase):
    def test_nothing_else_on_the_screen_ends_the_system_unasked(self):
        found = []
        for path in [*SHELL.rglob('*.qml'), *SHELL.rglob('*.js'), PROJECT / 'desktop/shell/default/omarchy/omarchy-menu.jsonc',
                     PROJECT / 'desktop/shell/labwc-rc.xml']:
            for line in path.read_text().splitlines():
                if re.search(r'omarchy-system"?[, ]+"?(reboot|shutdown|firmware)|systemctl"?[, ]+"?(reboot|poweroff|halt|kexec)', line):
                    found.append(f'{path.name}: {line.strip()}')
        self.assertEqual(found, [])

    def test_the_shell_takes_the_menus_call(self):
        home = (SHELL / 'plugins/home/Home.qml').read_text()
        self.assertIn('function askPower(action: string): string { return powerSheet.ask(action) }', home)

    def test_the_command_itself_never_asks(self):
        self.assertNotIn('askPower', (PROJECT / 'desktop/shell/bin/omarchy-system').read_text())


if __name__ == '__main__':
    unittest.main()
