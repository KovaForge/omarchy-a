import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Commons as Commons
import qs.Ui

// What Power held offers, as on a phone: Lock, Log out, Restart, Power off
// (in the theme's urgent colour), and Omarchy Menu for everything else, on a
// card in the app menu's style, centred over the screen under the app menu's
// overlay. The icons are the Omarchy menu's own for the same actions.
// A tap beside it, or Escape, puts it away. The power daemon opens it
// (omarchy-power-hold → omarchy-shell omarchy.home powerMenu).
// FORK PATCH (OAIP007): Restart and Power off ask first on a device that
// needs a computer to start Linux again, here and from the Omarchy menu
// (omarchy-shell omarchy.home askPower). `omarchy-system` itself never asks.
Item {
  id: root

  property bool opened: false

  // "reboot" or "shutdown" while the question about it is open.
  property string asking: ""
  // Apple's boot chain starts iOS or iPadOS; Linux comes back only from a
  // computer (orchard: tethered on every one of these). Other boards start it
  // themselves.
  readonly property bool needsComputer: Commons.PanelGeometry.panelCompatibles.some(function(name) { return name.indexOf("apple,") === 0 })

  function open() { root.opened = true }
  function close() { root.opened = false; root.asking = "" }
  function toggle() { if (root.opened || root.asking) root.close(); else root.open() }

  function ask(action) {
    if (action !== "reboot" && action !== "shutdown") return "unknown action"
    root.close()
    if (root.needsComputer) {
      question.selectedIndex = 0
      settle.restart()
      root.asking = action
    } else {
      Quickshell.execDetached(["omarchy-system", action])
    }
    return "ok"
  }

  readonly property var entries: [
    { text: Commons.I18n.t("power.lock"), icon: "\uf023", command: ["omarchy-system-lock"] },
    { text: Commons.I18n.t("power.logout"), icon: "\u{f0343}", command: ["omarchy-system", "logout"] },
    { text: Commons.I18n.t("power.restart"), icon: "\u{f0709}", ask: "reboot" },
    { text: Commons.I18n.t("power.off"), icon: "\u{f0425}", urgent: true, ask: "shutdown" },
    { text: Commons.I18n.t("power.menu"), icon: "\ue900", iconFont: "omarchy",
      command: ["omarchy-shell", "shell", "toggle", "omarchy.menu", "{\"menu\":\"root\"}"] }
  ]

  function run(entry) {
    if (entry.ask) { root.ask(entry.ask); return }
    root.close()
    Quickshell.execDetached(entry.command)
  }

  // The second tap of a double tap on Power off must not answer the question.
  Timer { id: settle; interval: 600 }

  OverlayWindow {
    id: panel
    shown: root.opened || root.asking !== ""
    WlrLayershell.namespace: "omarchy-power-menu"

    Item {
      anchors.fill: parent
      focus: true
      Keys.onPressed: function(event) {
        if (root.asking) event.accepted = question.handleKey(event)
        else if (event.key === Qt.Key_Escape) { root.close(); event.accepted = true }
      }

      // Over the screen, the app menu's overlay: the card stands out.
      Rectangle {
        visible: root.opened
        anchors.fill: parent
        color: Commons.Color.menu.scrim
      }

      // A tap beside the card only puts it away.
      MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        onPressed: root.close()
      }

      BorderSurface {
        id: card
        visible: root.opened
        anchors.centerIn: parent
        // The Omarchy menu's card: its width, padding and row spacing.
        width: Math.min(Style.space(300), parent.width - Style.gapsOut * 2)
        // Border and padding on every side, so the bottom matches the rest.
        height: column.implicitHeight + contentTopInset + contentBottomInset
        radius: Style.cornerRadius
        color: Commons.Color.popups.background
        borderSpec: Border.surfaceSpec("popups", "border", Commons.Color.popups.border, Style.normalBorderWidth)
        padding: Style.spacing.panelPadding

        MouseArea { anchors.fill: parent }

        Column {
          id: column
          x: card.contentLeftInset
          y: card.contentTopInset
          width: card.width - card.contentLeftInset - card.contentRightInset
          spacing: Style.spacing.xs

          Repeater {
            model: root.entries
            MenuRow {
              required property var modelData
              large: true
              text: modelData.text
              icon: modelData.icon
              iconFont: modelData.iconFont || Style.font.menuFamily
              tint: modelData.urgent ? Commons.Color.urgent : Commons.Color.popups.text
              onTriggered: root.run(modelData)
            }
          }
        }
      }

      ConfirmDialog {
        id: question
        objectName: "powerQuestion"
        anchors.fill: parent
        opened: root.asking !== ""
        large: true
        message: Commons.I18n.t("power.needsComputer")
        confirmText: root.asking === "reboot" ? Commons.I18n.t("power.restart") : Commons.I18n.t("power.shutDown")
        background: Commons.Color.popups.background
        foreground: Commons.Color.popups.text
        scrim: Commons.Color.menu.scrim
        fontFamily: Style.font.menuFamily
        onCanceled: root.close()
        onConfirmed: {
          if (settle.running) return
          var action = root.asking
          root.close()
          Quickshell.execDetached(["omarchy-system", action])
        }
      }
    }
  }
}
