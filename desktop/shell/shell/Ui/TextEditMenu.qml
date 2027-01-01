import QtQuick
import QtQuick.Controls as QQC
import qs.Commons

// The menu a finger held on a text field opens above itself: Paste when the
// clipboard has text, and Cut, Copy and Select all when the field has some.
// A password field offers Paste only, so its text can never be copied out.
//
// The menu never takes the focus, so the field keeps it and the on-screen
// keyboard stays. A press elsewhere closes it. `field` is a TextField or a
// TextInput. Never put it on the lock screen: the clipboard must not be
// reachable while the device is locked.
QQC.Popup {
  id: root

  required property Item field
  property bool pasteOnly: false

  readonly property bool _filled: field.length > 0
  readonly property bool _copyable: !pasteOnly && field.echoMode === TextInput.Normal
  readonly property var entries: {
    var list = []
    if (_filled && _copyable && !field.readOnly) list.push("cut")
    if (_filled && _copyable) list.push("copy")
    if (field.canPaste) list.push("paste")
    if (_filled && _copyable && field.selectedText.length < field.length) list.push("selectAll")
    return list
  }

  // Opens above the point of the press, in the field's coordinates; the
  // margins keep it inside the window.
  function openAt(px, py) {
    field.forceActiveFocus()
    if (entries.length === 0) return
    x = px - implicitWidth / 2
    y = py - implicitHeight - Style.space(12)
    open()
  }

  function run(entry) {
    if (entry === "selectAll") {
      field.selectAll()
      return
    }
    // With nothing selected, Cut and Copy take the whole text.
    if (entry !== "paste" && field.selectedText.length === 0) field.selectAll()
    if (entry === "cut") field.cut()
    else if (entry === "copy") field.copy()
    else if (entry === "paste") paste()
    close()
  }

  // A passphrase copied with its line often brings the line break, so a paste
  // loses those at its ends.
  function paste() {
    var start = field.selectedText.length > 0 ? field.selectionStart : field.cursorPosition
    field.paste()
    var pasted = field.text.substring(start, field.cursorPosition)
    var tail = pasted.length - pasted.replace(/[\r\n\u2028\u2029]+$/, "").length
    if (tail > 0) field.remove(field.cursorPosition - tail, field.cursorPosition)
    var head = pasted.length - tail - pasted.substring(0, pasted.length - tail).replace(/^[\r\n\u2028\u2029]+/, "").length
    if (head > 0) field.remove(start, start + head)
  }

  parent: field
  focus: false
  modal: false
  padding: Style.space(4)
  margins: Style.space(4)
  closePolicy: QQC.Popup.CloseOnPressOutside | QQC.Popup.CloseOnEscape
  onEntriesChanged: if (entries.length === 0) close()

  background: Rectangle {
    color: Color.popups.background
    border.color: Color.popups.border
    border.width: 1
    radius: Style.cornerRadius
  }

  contentItem: Row {
    Repeater {
      model: root.entries

      Rectangle {
        required property string modelData
        objectName: "textEdit." + modelData
        implicitWidth: Math.max(Style.space(44), label.implicitWidth + Style.space(24))
        implicitHeight: Math.max(44, Style.space(44))
        radius: Style.cornerRadius
        color: tap.pressed ? Style.selectionFillFor(Color.popups.text, Color.accent) : "transparent"

        Text {
          id: label
          anchors.centerIn: parent
          text: I18n.t("textEdit." + parent.modelData)
          color: Color.popups.text
          font.family: Style.font.family
          font.pixelSize: Style.font.body
        }

        // A handler, not a button: it takes no focus from the field.
        TapHandler {
          id: tap
          onTapped: root.run(parent.modelData)
        }
      }
    }
  }
}
