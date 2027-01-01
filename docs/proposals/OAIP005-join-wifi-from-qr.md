# OAIP005: Join a Wi-Fi network from its QR code

| Field | Value |
| --- | --- |
| Status | Accepted |
| Upstream | To be discussed in [camera#20](https://github.com/OrchardLinux/camera/issues/20) |
| Where the code is | [KovaForge/camera](https://github.com/KovaForge/camera) |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

Reading a Wi-Fi code did not help anyone join the network:

1. **Wrong text.** Copy puts the whole code on the clipboard (`WIFI:T:...;S:...;P:...;;`), not the passphrase, so pasting it as a passphrase fails. The button says "Copy Wi-Fi", which does not tell.
2. **Lost text.** `wl-clipboard` is not installed on the device, so the copy lives inside Camera and is gone when Camera closes (`Controller::copyQr`).
3. **No paste.** The Wi-Fi panel has no way to paste by touch. See OAIP001.

## Design

**First package**
- Copy puts only the passphrase on the clipboard, with the escapes `\;` `\,` `\:` `\"` `\\` undone. The button says **Copy password**. An open network has no such button.
- The package depends on `wl-clipboard`, so that the copy stays after Camera closes. It stays marked as sensitive.

**Next**
- The main action becomes **Join**, with the network's name beside it. One tap joins through NetworkManager and the button reports the result. Copy password stays as the second action.
- The passphrase goes to NetworkManager over D-Bus or standard input, never as a command argument, and never into a log.
- WPA2, WPA3, open and hidden networks. Anything else, such as WEP or company sign-in, offers Copy only and says why.

## Checks

- Tests with escaped characters, a missing passphrase, a hidden network, non-Latin names and broken codes.
- On the iPad: scan, copy, close Camera, paste in the Wi-Fi panel. Then scan and join.
