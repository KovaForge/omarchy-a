# OAIP005: Join a Wi-Fi network from its QR code

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | To be discussed in [camera#20](https://github.com/OrchardLinux/camera/issues/20) |
| Where the code is | [KovaForge/OmaCamera](https://github.com/KovaForge/OmaCamera) |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

Reading a Wi-Fi code did not help anyone join the network:

1. **Wrong text.** Copy puts the whole code on the clipboard (`WIFI:T:...;S:...;P:...;;`), not the passphrase, so pasting it as a passphrase fails. The button says "Copy Wi-Fi", which does not tell.
2. **Lost text.** `wl-clipboard` is not installed on the device, so the copy lives inside Camera and is gone when Camera closes (`Controller::copyQr`).
3. **No paste.** The Wi-Fi panel has no way to paste by touch. See OAIP001.

## Design

All in `omacam 0.1.2+kovaforge.3-1` (commits `ff1e36c` and `47fec71`, then the fixes `e5d15b8`, `b5001ef` and `0fb284f`).

- **Join** is the main action, with the network's name beside it. One tap joins through NetworkManager over D-Bus, on its own thread, and the button reports the result.
- **Copy password** is the second action. It puts only the passphrase on the clipboard, with the escapes undone. An open network has no such button.
- A saved profile with the same name and passphrase is used and never changed. A profile that Camera added is removed when the join fails.
- The passphrase is never a command argument and never goes into a log. Camera forgets it when the chip goes, or when a running join ends.
- Closing Camera during a join removes the new profile unless it has already connected.
- WPA2, WPA3, open and hidden networks can be joined. WEP, company sign-in, unknown security and incomplete codes offer Copy only and say why.
- The package depends on `wl-clipboard`, so that the copy stays after Camera closes (it stays marked as sensitive), and on `networkmanager`.

Known limit: a code that says `WPA` for a WPA3-only network is not retried as WPA3.

## Checks

- Tests in `tests/tst_qr.cpp`, `tests/tst_wifijoin.cpp` and `tests/tst_controller.cpp`, with a stand-in NetworkManager, including failed and timed-out joins. 7 of 7 test programs pass on x86 and ARM.
- Not checked: the app on the iPad, a real join, armv7h tests.
- On the iPad, still to do: scan, copy, close Camera, paste in the Wi-Fi panel (needs OAIP001). Then scan and join.
