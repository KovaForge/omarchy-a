import QtQuick

// Put inside a text field: a finger held on it opens TextEditMenu (Paste and,
// where text may be copied out, Cut, Copy and Select all). Never on the lock
// screen.
Item {
  id: root

  property Item field: parent
  // A secret, or a field that keeps no selection: nothing but Paste.
  property bool pasteOnly: false

  function close() { if (menu.item) menu.item.close() }

  anchors.fill: parent

  // A tap and a drag stay the field's own.
  TapHandler {
    onLongPressed: {
      menu.active = true
      menu.item.openAt(point.position.x, point.position.y)
    }
  }
  // Made on the first hold.
  Loader {
    id: menu
    active: false
    sourceComponent: TextEditMenu { field: root.field; pasteOnly: root.pasteOnly }
  }
  Connections {
    target: root.field
    function onVisibleChanged() { root.close() }
    function onEnabledChanged() { root.close() }
  }
}
