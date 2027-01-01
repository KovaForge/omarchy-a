# OAIP002: Chrome as the default browser instead of Firefox

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | Our own choice, not proposed |
| Where the code is | This repository, and the dependencies in our `omarchy-a` package recipe |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

The `omarchy-a` package requires `firefox` and `omafox`, so Firefox cannot be removed. `omarchy-launch-browser` always starts Firefox when it is installed, and `mimeapps.list` names it for links and pages. We want Chrome.

## Design

- On 64-bit boards the package depends on `google-chrome`, from Omarchy's own repository, in place of `firefox` and `omafox`.
- `mimeapps.list`, `omarchy-launch-browser`, `omarchy-launch-webapp`, the dock and the home screen use Chrome. A private window is `--incognito`.
- Firefox's own settings files stay where they do no harm, to keep the patch small.
- A new installation also needs Omarchy's Chrome policies and flags, which `omarchy-install-browser chrome` sets up.

## Checks

- Done on the iPad on 1 January 2027, by hand and before the patch: Chrome 159 installs from the signed package, starts, draws on the GPU (WebGL reports the PowerVR A10 through Zink) and is the default browser.
- Commit `7fbce6d`: recipe, default browser and launcher, with tests on a PC. The dock has no browser of its own and the home screen already has a Chrome icon.
- Left: installing it, removing Firefox, and links opened from other apps. `system/orchard-packages.txt` (image builds) still lists `omafox`.
- About 1.6 GB is the sum of Chrome's process sizes with one page open. It counts shared memory several times, so measure it properly against Firefox.
