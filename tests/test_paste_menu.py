"""Holding a text field opens Paste (OAIP001): the shared field and its menu, run in Qt with touch events."""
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
RUNNER = shutil.which('qmltestrunner') or shutil.which('qmltestrunner', path='/usr/lib/qt6/bin')

# The parts of qs.Commons the field and its menu read, without Quickshell.
STUBS = {
    'Style': '''property int cornerRadius: 0
  property QtObject font: QtObject { property string family: "monospace"; property int body: 14; property int bodySmall: 12; property int iconLarge: 20 }
  property QtObject spacing: QtObject {
    property int controlPaddingX: 8; property int controlPaddingY: 6; property int inputPaddingY: 6
    property int md: 8; property int controlHeight: 30; property int numberFieldWidth: 120
  }
  function space(value) { return value }
  function selectionFillFor(foreground, accent) { return "#444444" }
  function controlFill(focused, hot, foreground, accent) { return "#222222" }''',
    'Color': '''property color foreground: "#ffffff"
  property color accent: "#88aaff"
  property color background: "#101315"
  property QtObject popups: QtObject {
    property color background: "#101315"
    property color text: "#ffffff"
    property color border: "#88aaff"
  }
  property QtObject polkit: QtObject { property color textError: "#ff5555" }''',
    'Border': '''function controlSpec(state, foreground, accent) { return ({}) }
  function left(spec) { return 1 }
  function right(spec) { return 1 }
  function top(spec) { return 1 }
  function bottom(spec) { return 1 }''',
    'I18n': '''function t(key) { return key }''',
    'Util': '''function alpha(color, value) { return color }''',
}

CASES = '''
import QtQuick
import QtTest
import qs.Ui

Item {
  width: 600; height: 400
  TextField { id: plain; x: 100; y: 200; width: 300 }
  TextField { id: secret; x: 100; y: 300; width: 300; password: true }
  TextInput { id: clipboard; visible: false }
  // The fields that are a plain TextInput, and one that may only be pasted in.
  TextInput { id: bare; x: 100; y: 100; width: 300; height: 30; PasteOnHold {} }
  TextInput { id: limited; x: 100; y: 150; width: 300; height: 30; PasteOnHold { pasteOnly: true } }
  NumberField { id: number; x: 100; y: 40; value: 42; to: 999 }
  PolkitField { id: prompt; x: 100; y: 340; width: 400; height: 40 }

  TestCase {
    name: "PasteMenu"
    when: windowShown

    function setClipboard(text) {
      clipboard.text = text
      clipboard.selectAll()
      clipboard.copy()
    }
    function hold(field) {
      var touch = touchEvent(field)
      touch.press(0, field, 20, field.height / 2).commit()
      wait(1200)
      touch.release(0, field, 20, field.height / 2).commit()
      wait(50)
    }
    function item(field, entry) {
      return findChild(field.Window.window.contentItem, "textEdit." + entry)
    }
    function entries(field) {
      return ["cut", "copy", "paste", "selectAll"].filter(function(name) {
        var found = item(field, name)
        return found !== null && found.visible
      })
    }
    function choose(field, entry) {
      var found = item(field, entry)
      verify(found !== null, entry)
      touchEvent(found).press(0, found).commit()
      touchEvent(found).release(0, found).commit()
      wait(50)
    }
    function init() {
      mouseClick(plain.parent, 5, 5)
      plain.text = ""
      secret.text = ""
      bare.text = ""
      limited.text = ""
      secret.revealed = false
      wait(200)
    }

    function test_empty_field_offers_paste_and_pastes() {
      setClipboard("correct horse")
      hold(plain)
      compare(entries(plain), ["paste"])
      choose(plain, "paste")
      compare(plain.text, "correct horse")
      verify(plain.activeFocus)
      compare(entries(plain), [])
    }
    function test_filled_field_offers_everything() {
      setClipboard("new")
      plain.text = "old"
      hold(plain)
      compare(entries(plain), ["cut", "copy", "paste", "selectAll"])
      choose(plain, "cut")
      compare(plain.text, "")
      hold(plain)
      choose(plain, "paste")
      compare(plain.text, "old")
    }
    function test_password_offers_paste_only_even_when_shown() {
      setClipboard("secret words")
      secret.text = "abc"
      secret.revealed = true
      hold(secret)
      compare(entries(secret), ["paste"])
    }
    function test_paste_replaces_the_selection_without_end_line_breaks() {
      setClipboard("\\nline\\n")
      plain.text = "ab"
      plain.select(1, 2)
      hold(plain)
      plain.select(1, 2)
      choose(plain, "paste")
      compare(plain.text, "aline")
    }
    function test_a_plain_text_input_has_the_same_menu() {
      setClipboard("x")
      bare.text = "abc"
      hold(bare)
      compare(entries(bare), ["cut", "copy", "paste", "selectAll"])
    }
    function test_paste_only_where_asked() {
      setClipboard("x")
      limited.text = "abc"
      hold(limited)
      compare(entries(limited), ["paste"])
    }
    // The MouseArea over the password field takes a hold meant for the field.
    function test_the_password_prompt_under_its_mouse_area() {
      setClipboard("hunter two")
      var input = findChild(prompt, "passwordInput")
      hold(input)
      compare(entries(input), ["paste"])
      choose(input, "paste")
      compare(input.text, "hunter two")
      compare(prompt.cancelled, 0)
      input.text = ""
    }
    function test_a_number_field() {
      setClipboard("7")
      var input = number.field.contentItem
      hold(input)
      compare(entries(input), ["cut", "copy", "paste", "selectAll"])
    }
    function test_a_press_elsewhere_closes() {
      setClipboard("x")
      hold(plain)
      compare(entries(plain), ["paste"])
      mouseClick(plain.parent, 5, 5)
      wait(200)
      compare(entries(plain), [])
    }
    function test_a_tap_opens_nothing() {
      setClipboard("x")
      touchEvent(plain).press(0, plain).commit()
      touchEvent(plain).release(0, plain).commit()
      wait(100)
      compare(entries(plain), [])
    }
  }
}
'''


def password_prompt():
    """The field of the administrator password prompt as the shell has it, with what is laid over it."""
    lines = (SHELL / 'plugins/polkit/PolkitAgent.qml').read_text().splitlines()
    field = next(i for i, line in enumerate(lines) if line.strip() == 'id: passwordInput')
    start = next(i for i in range(field, 0, -1) if lines[i].strip() == 'Item {')
    indent = len(lines[start]) - len(lines[start].lstrip())
    end = next(i for i in range(start + 1, len(lines)) if lines[i] == ' ' * indent + '}')
    block = '\n'.join(lines[start:end + 1]).replace('id: passwordInput', 'id: passwordInput\nobjectName: "passwordInput"')
    return '''import QtQuick
import qs.Commons
import qs.Commons as Commons
import qs.Ui

Item {
  id: root
  property int fieldHeight: 40
  property color accent: "#88aaff"
  property color foreground: "#ffffff"
  property string fontFamily: "monospace"
  property bool responseVisible: false
  property bool submitted: false
  property bool errorFlash: false
  property bool dialogVisible: true
  property int cancelled: 0
  function submitResponse() {}
  function cancelRequest() { cancelled += 1 }
''' + block + '\n}\n'


@unittest.skipUnless(RUNNER, 'needs Qt 6 qmltestrunner')
class PasteMenu(unittest.TestCase):
    def test_hold_menu_with_touch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            commons = root / 'qs/Commons'
            ui = root / 'qs/Ui'
            commons.mkdir(parents=True)
            ui.mkdir()
            for name, body in STUBS.items():
                (commons / f'{name}.qml').write_text(f'pragma Singleton\nimport QtQuick\nQtObject {{\n  {body}\n}}\n')
            (commons / 'qmldir').write_text('module qs.Commons\n' + ''.join(
                f'singleton {name} 1.0 {name}.qml\n' for name in STUBS))
            for name in ('TextField.qml', 'TextEditMenu.qml', 'PasteOnHold.qml', 'NumberField.qml'):
                shutil.copy(SHELL / 'Ui' / name, ui / name)
            (ui / 'BorderSurface.qml').write_text('import QtQuick\nRectangle { property var borderSpec }\n')
            (ui / 'qmldir').write_text('module qs.Ui\nBorderSurface 1.0 BorderSurface.qml\n'
                                       'PasteOnHold 1.0 PasteOnHold.qml\n'
                                       'TextEditMenu 1.0 TextEditMenu.qml\nTextField 1.0 TextField.qml\n'
                                       'NumberField 1.0 NumberField.qml\n')
            (root / 'tst_paste.qml').write_text(CASES)
            (root / 'PolkitField.qml').write_text(password_prompt())
            result = subprocess.run([RUNNER, '-import', tmp, '-input', str(root / 'tst_paste.qml')], text=True,
                                    capture_output=True, timeout=120,
                                    env={**os.environ, 'QT_QPA_PLATFORM': 'offscreen'})
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class PasteMenuPlaces(unittest.TestCase):
    def test_the_lock_screen_has_no_paste_menu(self):
        for path in (SHELL / 'plugins/lock').rglob('*.qml'):
            text = path.read_text()
            for word in ('TextField', 'TextEditMenu', 'PasteOnHold', 'paste('):
                self.assertNotIn(word, text, f'{path.name} reaches the clipboard: {word}')

    def test_every_other_text_field_has_the_menu(self):
        for path in SHELL.rglob('*.qml'):
            if 'lock' in path.parts:
                continue
            text = path.read_text()
            fields = len(re.findall(r'\bTextInput \{', text))
            if path.name == 'FilterInput.qml':
                fields = 1
            if fields:
                self.assertGreaterEqual(len(re.findall(r'\bPasteOnHold \{', text)), fields, path.name)
        self.assertIn('PasteOnHold {', (SHELL / 'Ui/TextField.qml').read_text())

    def test_every_entry_is_translated(self):
        strings = json.loads((PROJECT / 'desktop/shell/default/i18n/en/shell.json').read_text())
        for entry in ('cut', 'copy', 'paste', 'selectAll'):
            self.assertIn('textEdit.' + entry, strings)


if __name__ == '__main__':
    unittest.main()
