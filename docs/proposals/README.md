# Omarchy A Improvement Proposals (OAIP)

One proposal for each change this fork makes, or wants to make, to Omarchy A and its apps: the problem, the design, how it is checked, and whether it goes upstream. [PATCHES.md](../../PATCHES.md) lists the commits. This folder explains them.

## Rules

- Name files `OAIPnnn-short-title.md` with the next free number. Numbers are never reused.
- Every patch has a proposal before it goes into a build. Name its number in the commit message and in PATCHES.md.
- `Status` is one of `Draft`, `Accepted`, `In progress`, `Done`, `Rejected` or `Replaced by OAIPnnn`. `Done` means that it was seen working on a real device. Name the build.
- Every claim names the file, commit or test that supports it, or says that it was not checked.
- Bug fixes go upstream directly. New features and new screens need an issue there first. Our own choices stay here.
- This repository is public: no secrets, device IDs, addresses, network names or personal data.

## Index

| Number | Title | Status | Upstream |
| --- | --- | --- | --- |
| [OAIP001](OAIP001-hold-to-paste.md) | Hold a text field to paste | In progress | Bug fix, pull request after it works here |
| [OAIP002](OAIP002-chrome-default-browser.md) | Chrome as the default browser instead of Firefox | In progress | Our own choice, not proposed |
| [OAIP003](OAIP003-kovaforge-versions.md) | Versions of our builds: `+kovaforge.N` | In progress | Ours only |
| [OAIP004](OAIP004-camera-qr-codes.md) | Camera reads QR codes | In progress | [camera#20](https://github.com/OrchardLinux/camera/issues/20) |
| [OAIP005](OAIP005-join-wifi-from-qr.md) | Join a Wi-Fi network from its QR code | In progress | Part of camera#20, to be discussed there |
| [OAIP006](OAIP006-apps-opens-the-list.md) | Apps in the menu opens the list of apps | In progress | [omarchy-a#662](https://github.com/OrchardLinux/omarchy-a/issues/662), no pull request yet |
| [OAIP007](OAIP007-ask-before-power-off.md) | Ask before a shutdown or restart that needs a computer to undo | In progress | Fork only, not proposed: owner's choice |
| [OAIP008](OAIP008-picker-holds-the-keyboard.md) | An unseen wallpaper picker holds the on-screen keyboard | In progress | Bug fix, pull request after review here |
