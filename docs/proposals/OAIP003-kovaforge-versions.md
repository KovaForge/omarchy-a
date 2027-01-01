# OAIP003: Versions of our builds: `+kovaforge.N`

| Field | Value |
| --- | --- |
| Status | In progress |
| Upstream | Ours only. Never in an upstream pull request |
| Where the code is | The recipes of every package we build for the iPad |
| Author | KovaForge |
| Date | 2027-01-01 |

## Problem

A device must show whose build it runs, and its package manager must put our build in the right place among upstream's.

## Design

- The version is `<upstream version>+kovaforge.<N>`, for example `omarchy-a 0.6.4+kovaforge.1-1`. N goes up with each build that is installed, and starts again at 1 on a new upstream version.
- About shows it without extra code: `omarchy-version` prints the version of the `omarchy-a` package.
- PATCHES.md says which patches each N holds.

## Checks

Order checked with `vercmp`: `0.6.4+kovaforge.1-1` is newer than `0.6.4-4` and older than `0.6.5-1`, and `.10` comes after `.9`.

A kernel carries the suffix after the upstream version, `7.4.0+kovaforge.<N>-orchard-apple-16k`, because orchard's build puts the platform name last. `orchard kernel add` and the module paths accept the `+`.

About, fastfetch and Settings show the version through `omarchy-version`, which only drops the package release (`-1`). Nothing in the desktop splits the version at `+`, and `package-install` compares versions with `vercmp`.

## Updates

A build from upstream's edge channel, such as `0.6.4.1191.gHASH-1`, counts as newer than ours, and `omarchy-a-dev` replaces `omarchy-a`. Options, not applied:

- Hold our package with `IgnorePkg = omarchy-a` in `/etc/pacman.conf`. It blocks both, and upstream fixes wait until we rebuild.
- Later, our own signed package source listed above `[orchard]`. It needs a key and hosting.

