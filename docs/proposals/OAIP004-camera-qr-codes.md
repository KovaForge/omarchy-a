# OAIP004: Camera reads QR codes

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | [camera#20](https://github.com/OrchardLinux/camera/issues/20), then a pull request |
| Where the code is | [KovaForge/camera](https://github.com/KovaForge/camera), branch `qr-codes` |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

The camera app shows the live picture but does not read QR codes in it, as other phone and tablet cameras do.

## Design

- In Photo and Square modes a small button shows what the code holds. It is the app's only reaction: nothing opens by itself.
- A web link shows the full site name and **Open**. Only `http` and `https` can open. Anything else can only be copied.
- Decoding runs on a worker thread, one frame at a time. It stops while recording, when the window is hidden and in sleep.
- The content of a code is never logged.

## Checks

- A real Wi-Fi code was read on the iPad on 1 January 2027 with a test build.
- That test found two faults, both fixed under OAIP005 in `omacam 0.1.2+kovaforge.2-1` (the `+kovaforge.1` test package does not have the fixes): Copy put the whole code on the clipboard instead of the passphrase, and the copied text was gone once Camera closed.
- Commit `47fec71` (with OAIP005): 6 of 6 tests pass on x86. Not run on ARM.
- Left: figures for memory and processor use, review, package, pull request.
