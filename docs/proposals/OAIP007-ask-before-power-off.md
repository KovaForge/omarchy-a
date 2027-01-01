# OAIP007: Ask before a shutdown or restart that needs a computer to undo

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | Fork only, not proposed: owner's choice |
| Where the code is | This repository, for the build `0.6.4+kovaforge.3` |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

An iPad that is off or restarted does not come back into Linux by itself: its own boot chain starts iPadOS, and Linux needs a computer with `orchard launch`. Nothing says so, and one tap on Power off is enough.

## Design

- Shut Down and Restart ask first: "You'll need a computer to start Omarchy again." with Cancel, and Shut Down or Restart. Cancel has the focus, so Enter cancels. So do Escape, a tap outside, and holding Power again.
- There are two ways to them on the screen, and both ask: the menu that a long press on Power opens (`plugins/home/PowerMenu.qml`), and the rows `system.reboot` and `system.shutdown` of the Omarchy menu, which the home screen's search also finds. The rows now call `omarchy-shell omarchy.home askPower`.
- The question is the existing `Ui/ConfirmDialog.qml`, which gets a `large` setting with buttons 50 points high. Its other uses look as before.
- The confirming button does nothing for the first 0.6 s, because the second tap of a double tap on Power off could land on it.
- It asks on every device whose device tree names an `apple,` board. Nothing on the device says directly that it needs a computer, but Orchard's boot chain needs one on all of these. Other boards shut down and restart at once, as before.
- `omarchy-system reboot` and `omarchy-system shutdown` never ask, so terminals, SSH and updates do not wait. Lock, log out, sleep and the empty battery are not touched.
- If the home screen plugin is switched off, the two menu rows do nothing. The long press on Power already needs that plugin. Shutting down without the question instead would defeat its purpose.

## Checks

- `tests/test_power_question.py` runs the real menu and question in Qt, with touch and keys, at the sizes of an iPad in both orientations and of a small iPhone. `tests/test_menu_shutdown.py` covers the rows and the command.
- On a PC, in the real shell window at the iPad's size: both orientations by picture, and the keys.
- Left: the iPad, with a finger, up to Cancel. A real shutdown only when the owner wants one.
