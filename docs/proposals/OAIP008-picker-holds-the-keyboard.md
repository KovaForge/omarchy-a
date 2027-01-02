# OAIP008: An unseen wallpaper picker holds the on-screen keyboard

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | Bug fix, pull request after review here |
| Where the code is | This repository, not in a build yet |
| Author | KovaForge |
| Date | 2027-01-02 |

## Problem

The on-screen keyboard stayed open in apps with no text field, for example over the tools of a game. Seen on the iPad on 2 January 2027.

Read on the running iPad the same morning: the wallpaper picker (`shell/picker.qml`) had been running since 22:31 the evening before, still open, with its `omarchy-keyboard hold-while-open` child. While a hold is on, a text field going off does not put the keyboard away (`keyboard.c`, `field off`).

Why it was open and unseen: the session starts with `OMARCHY_START_LOCKED=1`, and the picker's own Quickshell process inherited it. `Startup.desktopHeld` was therefore true there, and only the main shell's lock service ever sets it to false. `OverlayWindow.qml` never mapped the window, but its keyboard session followed `shown`, not the window.

## Design

- `omarchy-picker-process` starts the picker without `OMARCHY_START_LOCKED`. It is opened from an unlocked desktop, and a session lock covers it anyway.
- `OverlayWindow.qml` holds the keyboard only while its window is mapped (`visible`).

## Not covered

A keyboard that a person opened by hand still stays when they switch to another app with no text field: Labwc tells the keyboard about text fields, not about focus changes between windows without one.

## Checks

- `tests/test_background_picker.py`: the picker process does not get the variable, on both renderer paths.
- `tests/test_desktop_held_until_lock.py`: the overlay's keyboard session follows the window.
- Left: the picker appearing, and the keyboard going away, on a tablet with the build.
