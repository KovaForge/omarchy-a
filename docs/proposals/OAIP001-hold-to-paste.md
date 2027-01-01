# OAIP001: Hold a text field to paste

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | Bug fix. Pull request after it works here. No report found on 1 January 2027 |
| Where the code is | This repository, `desktop/shell/shell/Ui/TextField.qml` first |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

On a touch screen nothing happens when a finger is held on a text field in the shell. Found in the Wi-Fi panel: a copied passphrase cannot be pasted there. Without a hardware keyboard there is no visible way to paste at all.

The passphrase field (`plugins/panels/network/Panel.qml`) is the shared `Ui/TextField.qml`, a plain Qt Quick Controls `TextField`. Neither has a hold action or a menu. A search of `desktop/shell/shell` found no paste action in any text field.

## Design

- Holding a text field opens a small menu above the finger: **Paste** when the clipboard has text, and **Cut**, **Copy** and **Select all** when the field has text.
- A password field offers Paste only. Its text can never be copied out.
- Paste replaces the selection, or inserts at the cursor. Line breaks at the ends are removed in single-line fields.
- The menu does not take the focus, so the on-screen keyboard stays. A tap elsewhere closes it.
- Put it in `Ui/TextField.qml`, so that every panel gets it. Then the fields that use `TextInput` directly: Settings, notification replies, the timezone search and the administrator password prompt.
- **Not on the lock screen.** The clipboard must not be reachable while the device is locked.
- Buttons at least 44 px high, in the theme's colours. Text through the translation files.

## Checks

- Tests for the menu's entries in empty, filled and password fields, and for the lock screen having none.
- On the iPad: copy text in Chrome, then paste it in the Wi-Fi panel and in Settings, in both orientations.

## First build (0.6.4+kovaforge.1)

- Commit `4c4e598`: the menu is `Ui/TextEditMenu.qml`, used by `Ui/TextField.qml`, so the panels' fields have it (Wi-Fi passphrase, Tailscale, agents, dropdown search). With nothing selected, Cut and Copy take the whole text.
- Tested on a PC: touch tests in Qt (`tests/test_paste_menu.py`), and a held mouse press in Quickshell on an isolated screen. Not on the iPad.

## Next build (0.6.4+kovaforge.2)

- Commit `f0f1c51`: `Ui/PasteOnHold.qml` puts the same menu in the fields that are a plain `TextInput`: launcher, menu and home search, number fields, Settings fields and searches, notification replies and the administrator password prompt. The search lines and the password prompt offer Paste only.
- The password prompt has a `MouseArea` over its field, which takes the hold, so the menu sits in that area (`8ec3be7`).
- Not in `.1`. Tested on a PC with touch tests; the fields in their panels have not been tried by hand or on the iPad.

## Not checked yet

- Whether apps outside the shell (foot, Files, Camera) have the same gap.
