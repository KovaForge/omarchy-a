# OAIP006: Apps in the menu opens the list of apps

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | Asked in [omarchy-a#662](https://github.com/OrchardLinux/omarchy-a/issues/662), no pull request yet |
| Where the code is | This repository, for the build `0.6.4+kovaforge.3` |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

With the home screen showing, a tap on Apps in the Omarchy menu closes the menu and does nothing else. Seen on the iPad on 1 January 2027.

The `apps` row in `desktop/shell/default/omarchy/omarchy-menu.jsonc` has the action `omarchy-shell omarchy.dock apps`, which `shell.qml` answers with `labwc --home`. On the home screen there is nowhere to go. The row is the same in upstream's `v0.6.4` and in `main` at `5be089c`, so none of our patches caused it.

## Design

- The row loses its action and keeps `"provider":"apps"`. The menu then treats it as a submenu and lists the installed apps in alphabetical order, with code that is already there.
- Super and the Home button still go to the home screen. Super runs `omarchy.dock apps` from `labwc-rc.xml`. The Home button has its own way, through `omarchy-home-button` and the shell's `home()`. Neither uses the menu row.
- The trade-off: from inside an app, Apps in the menu no longer goes to the home screen. Whether the row is meant to do that is upstream's choice, so the issue asks first.

## The personal file on the iPad

Until the build is installed, the iPad has the same row without the action in `~/.config/omarchy/extensions/omarchy-menu.jsonc`. **Delete that file when `0.6.4+kovaforge.3` is installed**, after checking that it holds nothing but the `apps` row. Left in place it does no harm now, but it would hide later changes to the row.

## Checks

- `tests/test_menu_apps.py` runs the menu's and the shell's own functions: a tap on the row and each of its names open the list, the old action only closes the menu, and Super and the Home button go home.
- On the iPad, with the personal file on `0.6.4+kovaforge.2`: the row has its arrow and the list opens. Opened by command, not with a finger.
- Left: the build itself on the iPad, and a tap with a finger.
