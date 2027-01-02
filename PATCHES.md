# Our patches on Omarchy A

Base: upstream [OrchardLinux/omarchy-a](https://github.com/OrchardLinux/omarchy-a) `v0.6.4` (`065140c84224b676277b706967d47652cc337733`). Our branch is `fork/v0.6.4`. A build of ours is versioned `0.6.4+kovaforge.N` (see Versions below).

Check this list against the branch: `git log --no-merges v0.6.4..fork/v0.6.4`.

| # | Where | What was wrong | Our issue | Commits | Upstream |
|---|---|---|---|---|---|
| 1 | `packaging/kovaforge/arch` (our copy of the package recipe), `mimeapps.list`, `omarchy-launch-browser` | The package required Firefox and started it for links and pages. We want Chrome on 64-bit tablets | [OAIP002](docs/proposals/OAIP002-chrome-default-browser.md) | `7fbce6d`, `537de9b` (from `.2`) | Not proposed: our own choice |
| 2 | `Ui/TextField.qml`, new `Ui/TextEditMenu.qml`, then `Ui/PasteOnHold.qml` for plain `TextInput` fields | Holding a text field did nothing, so a passphrase could not be pasted without a keyboard | [OAIP001](docs/proposals/OAIP001-hold-to-paste.md) | `4c4e598`, `f0f1c51`, `8ec3be7` (from `.2`) | Not proposed yet: a bug fix, pull request after it works here |
| 3 | `default/omarchy/omarchy-menu.jsonc` | Apps in the menu went to the home screen, so a tap did nothing visible when that was already showing. It now opens the list of apps | [OAIP006](docs/proposals/OAIP006-apps-opens-the-list.md) | `19ab9f5` (from `.3`) | Asked in [omarchy-a#662](https://github.com/OrchardLinux/omarchy-a/issues/662): issue open, no pull request yet |
| 4 | `plugins/home/PowerMenu.qml`, `plugins/home/Home.qml`, `Ui/ConfirmDialog.qml`, `omarchy-menu.jsonc`, `i18n/en/shell.json` | Shut Down and Restart went at once, although an iPhone or iPad then needs a computer to start Omarchy again. They now ask first | [OAIP007](docs/proposals/OAIP007-ask-before-power-off.md) | `b536b3f` (from `.3`) | Fork only, not proposed: owner's choice |
| 5 | `omarchy-picker-process`, `Ui/OverlayWindow.qml` | The wallpaper picker never appeared on a tablet that starts locked, stayed open unseen and held the on-screen keyboard up in every app | [OAIP008](docs/proposals/OAIP008-picker-holds-the-keyboard.md) | `9379214` (from `.4`) | Not proposed yet: a bug fix, pull request after review here |
| 6 | `tests/sealed.py`, `tests/test_0_sealed.py` and five test files | Running the tests on an installed Omarchy reached the real session: it locked the screen, started the screenshot tool and filed crash reports. The run is now sealed off, and a test that reaches for the session fails. Ours also guards `omarchy-system`, `ssh` and `scp` | No proposal: tests only, in no build | `13645d3` | Open: [omarchy-a#672](https://github.com/OrchardLinux/omarchy-a/pull/672) |

## Our tools (not for upstream, not in the package)

| File | What it does |
|---|---|
| `tools/ipad-deploy` | Installs our packages on a tablet over SSH and keeps what was there for `--undo`. Refuses kernels. Tests in `tests/test_ipad_deploy.py`. |

## Versions

- A package of ours is `<upstream version>+kovaforge.<N>`, for example `omarchy-a 0.6.4+kovaforge.1-1`. This holds for every package we build for the iPad from other people's software.
- N goes up by one with every build that goes on the iPad, and starts again at 1 on a new upstream version.
- A kernel of ours carries it in the release name: `7.4.0+kovaforge.N-orchard-apple-16k`. orchard's build puts `-orchard-apple-16k` last, so the suffix follows the upstream version.
- pacman ranks ours above `0.6.4-4` and below `0.6.5-1`, and also below an edge build such as `0.6.4.1191.gHASH-1`. See [OAIP003](docs/proposals/OAIP003-kovaforge-versions.md).
- Upstream pull requests never carry the suffix.

## What each build holds

| Build | Patches | Purpose |
|---|---|---|
| `omarchy-a` 0.6.4+kovaforge.1 | 1 (OAIP002), 2 (OAIP001) | Chrome in place of Firefox, hold to paste, About showing our version |
| Kernel 7.4.0+kovaforge.1 (upstream `linux` `bc59d8bd`) | None | Proves the route |
| `omarchy-a` 0.6.4+kovaforge.4 | 1 to 5 | Adds the fix for the unseen wallpaper picker that held the keyboard |

## How this fork works

- `main` is upstream's `main` as it was when the fork was made. Nothing is built from it. Our work goes on `fork/<tag>`, based on the release we use.
- GitHub Actions is off here, because upstream's workflows build and publish releases. Review them before switching it on.
- A tablet gets its desktop as the `omarchy-a` package from upstream's `[orchard]` repository, so a commit here does not reach a tablet by itself. The tablet is installed from our build and kept from being updated over it (`IgnorePkg`).
- Kernel, driver and installer changes belong in upstream's `orchard`, `linux` and `tools` repositories. Fork one of those only when a patch needs it.
- For a new upstream release, start `fork/<new tag>` from that tag and replay the patches in the order above.
- Upstream asks for screenshots and memory figures from a real device with every pull request. See `CONTRIBUTING.md`.

Drop a patch when an upstream release has it. Drop the fork when none is left.
