# Submodule Map

Structural map of every submodule: location, remote source, pinned commit
and actual checkout. Regenerate with: `bash scripts/gen-submodule-map.sh`

Generated: 2026-12-03T21:45:39Z

Total: 141 submodule paths

| Submodule | Remote | Pinned | Checked out | State |
|---|---|---|---|---|
| ADSFileSystem | https://github.com/robertpelloni/ADSFileSystem.git | `920b7b63d25d` | `920b7b63d25d` | in sync |
| AngelAgent | https://github.com/UnitedBeatsLLC/AngelAgent.git | `8bc75c5da522` | `a0a630b13dab` | ahead +9 |
| ArrowVortex | https://github.com/robertpelloni/ArrowVortex | `d0e69c391dff` | `d0e69c391dff` | in sync |
| CodeWhale-Extensions | https://github.com/robertpelloni/CodeWhale-Extensions.git | `9a30dee0c194` | `9a30dee0c194` | in sync |
| DataStreamBrowser | https://github.com/robertpelloni/DataStreamBrowser.git | `8aeb4461e30b` | `8aeb4461e30b` | in sync |
| FFmpeg | https://github.com/robertpelloni/FFmpeg | `4c2700257ce5` | `4c2700257ce5` | in sync |
| Folderum3-The-Last-Attempt | https://github.com/robertpelloni/Folderum3-The-Last-Attempt.git | `2541eb114b78` | `2541eb114b78` | in sync |
| GWEN | https://github.com/robertpelloni/GWEN.git | `d4e2ebcc68a4` | `d4e2ebcc68a4` | in sync |
| HyperNexus | https://gitlab.com/HyperNexusLLC/HyperNexus.git | `1ed46c713ad6` | `1ca94ca95794` | ahead +5 |
| HyperNexus2old | https://gitlab.com/robertpelloni/HyperNexus.git | `491f848f7244` | `491f848f7244` | in sync |
| JWildfire | https://github.com/robertpelloni/JWildfire.git | `e2539122e24d` | `e2539122e24d` | in sync |
| Maestro | https://github.com/robertpelloni/Maestro | `f492a7e02621` | `f492a7e02621` | in sync |
| MarbleBlast | https://github.com/robertpelloni/MarbleBlast | `1836894b1369` | `1836894b1369` | in sync |
| MilkDrop3 | https://github.com/robertpelloni/MilkDrop3.git | `254704aef2e0` | `254704aef2e0` | in sync |

## Known limitation (regenerator TODO)

The `State` and `Pinned` columns currently resolve correctly only for
TOP-LEVEL submodules. For nested paths (`AngelAgent/HyperNexus`,
`AngelAgent/HyperNexus/vendor/...`) `git ls-tree HEAD` is queried from the
workspace root, which has no entry for them - the pin lives in the parent
submodule's tree. Those rows are therefore omitted rather than shown wrong.

To finish this, resolve each nested path's pin from its immediate parent:

    parent=${name%/*}
    git -C "$parent" ls-tree HEAD -- "${name##*/}"

Verified counts (2026-12-03): 141 submodule paths recursive, 68 top-level.
