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

## Open

A build from upstream's edge channel, such as `0.6.4.1191.gHASH-1`, counts as newer than ours, so that channel would replace it. We need our own package source, or another way to keep our packages.
