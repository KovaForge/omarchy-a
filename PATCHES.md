# Our patches on Omarchy A

Base: upstream [OrchardLinux/omarchy-a](https://github.com/OrchardLinux/omarchy-a) `v0.6.4` (`065140c84224b676277b706967d47652cc337733`). Our branch is `fork/v0.6.4`. A build of ours is versioned `0.6.4+kovaforge.N`.

Check this list against the branch: `git log --no-merges v0.6.4..fork/v0.6.4`.

| # | Where | What was wrong | Our issue | Commits | Upstream |
|---|---|---|---|---|---|

No patches yet. Apart from this file and our tools below, the branch is upstream's.

## Our tools (not for upstream, not in the package)

| File | What it does |
|---|---|
| `tools/ipad-deploy` | Installs our packages on a tablet over SSH and keeps what was there for `--undo`. Refuses kernels. |

## How this fork works

- `main` is upstream's `main` as it was when the fork was made. Nothing is built from it. Our work goes on `fork/<tag>`, based on the release we use.
- GitHub Actions is off here, because upstream's workflows build and publish releases. Review them before switching it on.
- A tablet gets its desktop as the `omarchy-a` package from upstream's `[orchard]` repository, so a commit here does not reach a tablet by itself. When the first patch lands, the tablet has to be installed from our build and kept from being updated over it.
- Kernel, driver and installer changes belong in upstream's `orchard`, `linux` and `tools` repositories. Fork one of those only when a patch needs it.
- For a new upstream release, start `fork/<new tag>` from that tag and replay the patches in the order above.
- Upstream asks for screenshots and memory figures from a real device with every pull request. See `CONTRIBUTING.md`.

Drop a patch when an upstream release has it. Drop the fork when none is left.
