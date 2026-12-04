# Submodule Map

Structural map of every submodule: location, remote source, pinned
commit, and what is actually checked out.

Regenerate with: `bash scripts/gen-submodule-map.sh`

Generated: 2026-12-04T06:09:09Z

Total submodule paths: 141

## Legend

- **pinned** - the commit the parent records (the gitlink)
- **checked out** - what is on disk right now
- **state**:
  - `in sync` - pin matches the checkout
  - `ahead +N` - local work the parent has not recorded
  - `behind -N` - parent pin is newer than the checkout
  - `diverged` - both directions
  - `unreachable pin` - the pinned commit does not exist in the
    submodule. A dangling pin, usually left by an earlier history
    rewrite. Safe to advance once you confirm the checkout is pushed
    and merged upstream (0 unpushed, HEAD an ancestor of origin/main).

## Submodules

| Submodule | Remote | Pinned | Checked out | State |
|---|---|---|---|---|
| ADSFileSystem | https://github.com/robertpelloni/ADSFileSystem.git | `920b7b63d25d` | `920b7b63d25d` | in sync |
| AngelAgent | https://github.com/UnitedBeatsLLC/AngelAgent.git | `8bc75c5da522` | `96bcdfb43f28` | ahead +13 |
| AngelAgent/HyperNexus | https://github.com/HyperNexusLLC/HyperNexus.git | `83a558256373` | `83a558256373` | in sync |
| AngelAgent/HyperNexus/lumbros.me | https://github.com/candlestixxx/lumbros.me | `16261e00c12a` | `16261e00c12a` | in sync |
| AngelAgent/HyperNexus/vendor/deepseek-harness | https://github.com/deepseek-ai/deepseek-harness.git | `e8f7b93a3449` | `e8f7b93a3449` | in sync |
| AngelAgent/HyperNexus/vendor/grok-build | https://github.com/xai-org/grok-build.git | `2bdd1d6a6369` | `2bdd1d6a6369` | in sync |
| ArrowVortex | https://github.com/robertpelloni/ArrowVortex | `d0e69c391dff` | `d0e69c391dff` | in sync |
| ArrowVortex/ddc_onset | https://github.com/robertpelloni/ddc_onset | `f35cf13f8b79` | `f35cf13f8b79` | in sync |
| ArrowVortex/ffr-difficulty-model | https://github.com/robertpelloni/ffr-difficulty-model.git | `0574a001c065` | `0574a001c065` | in sync |
| ArrowVortex/lib/ddc | https://github.com/robertpelloni/ddc.git | `b9f6b51bc39e` | `f0b3eef08aee` | diverged +3/-3 |
| ArrowVortex/lib/ddc/ddc_onset | https://github.com/robertpelloni/ddc_onset | `5ff36228e06f` | `5ff36228e06f` | in sync |
| ArrowVortex/lib/ddc/ffr-difficulty-model | https://github.com/robertpelloni/ffr-difficulty-model | `c637d41489b8` | `c637d41489b8` | in sync |
| ArrowVortex/odcnn | https://github.com/robertpelloni/odcnn | `6971c07139fd` | `6971c07139fd` | in sync |
| CodeWhale-Extensions | https://github.com/robertpelloni/CodeWhale-Extensions.git | `9a30dee0c194` | `9a30dee0c194` | in sync |
| DataStreamBrowser | https://github.com/robertpelloni/DataStreamBrowser.git | `8aeb4461e30b` | `8aeb4461e30b` | in sync |
| FFmpeg | https://github.com/robertpelloni/FFmpeg | `4c2700257ce5` | `4c2700257ce5` | in sync |
| Folderum3-The-Last-Attempt | https://github.com/robertpelloni/Folderum3-The-Last-Attempt.git | `2541eb114b78` | `2541eb114b78` | in sync |
| GWEN | https://github.com/robertpelloni/GWEN.git | `d4e2ebcc68a4` | `d4e2ebcc68a4` | in sync |
| HyperNexus | https://gitlab.com/HyperNexusLLC/HyperNexus.git | `1ed46c713ad6` | `0c00c860fb6d` | ahead +14 |
| HyperNexus/lumbros.me | https://github.com/candlestixxx/lumbros.me | `16261e00c12a` | `16261e00c12a` | in sync |
| HyperNexus/vendor/deepseek-harness | https://github.com/deepseek-ai/deepseek-harness.git | `e8f7b93a3449` | `e8f7b93a3449` | in sync |
| HyperNexus/vendor/grok-build | https://github.com/xai-org/grok-build.git | `2bdd1d6a6369` | `2bdd1d6a6369` | in sync |
| HyperNexus2old | https://gitlab.com/robertpelloni/HyperNexus.git | `491f848f7244` | `491f848f7244` | in sync |
| HyperNexus2old/lumbros.me | https://gitlab.com/robertpelloni/HyperNexus.git | `16261e00c12a` | `491f848f7244` | unreachable pin |
| HyperNexus2old/vendor/deepseek-harness | https://gitlab.com/robertpelloni/HyperNexus.git | `639ed0153972` | `491f848f7244` | unreachable pin |
| HyperNexus2old/vendor/grok-build | https://gitlab.com/robertpelloni/HyperNexus.git | `2bdd1d6a6369` | `491f848f7244` | unreachable pin |
| JWildfire | https://github.com/robertpelloni/JWildfire.git | `e2539122e24d` | `e2539122e24d` | in sync |
| Maestro | https://github.com/robertpelloni/Maestro | `f492a7e02621` | `f492a7e02621` | in sync |
| MarbleBlast | https://github.com/robertpelloni/MarbleBlast | `1836894b1369` | `1836894b1369` | in sync |
| MilkDrop3 | https://github.com/robertpelloni/MilkDrop3.git | `254704aef2e0` | `254704aef2e0` | in sync |
| MilkDrop3/bg | https://github.com/robertpelloni/bg.git | `8f5f25ac54cd` | `8f5f25ac54cd` | in sync |
| MilkDrop3/bg/bobsgameonlinejava | https://github.com/robertpelloni/bobsgameonlinejava.git | `22c43ae9d1de` | `22c43ae9d1de` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/bobcoin | https://github.com/robertpelloni/bobcoin | `546d3cb2b12e` | `546d3cb2b12e` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/aseprite-file | https://github.com/elgopher/aseprite-file | `06b6189291d3` | `06b6189291d3` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/bobui | https://github.com/robertpelloni/bqt | `c7e1fc7059ab` | `c7e1fc7059ab` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/bobui/submodules/juce | https://github.com/juce-framework/JUCE | `3ba67d4585e9` | `3ba67d4585e9` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/bobui/submodules/ultimatepp | https://github.com/ultimatepp/ultimatepp | `5276c666b913` | `5276c666b913` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/commons-lang | https://github.com/apache/commons-lang | `581ce79c4d39` | `581ce79c4d39` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/jinput | https://github.com/jinput/jinput | `f79007c545a9` | `f79007c545a9` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/lwjgl3 | https://github.com/LWJGL/lwjgl3 | `39df87f218b5` | `39df87f218b5` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/lz4-java | https://github.com/lz4/lz4-java | `be9ce5759ec6` | `be9ce5759ec6` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/lz4-java/src/lz4 | https://github.com/lz4/lz4.git | `5ff839680134` | `5ff839680134` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/micromod | https://github.com/martincameron/micromod | `83b5d9aebddb` | `83b5d9aebddb` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/mysql-connector-j | https://github.com/mysql/mysql-connector-j | `1363d9bf5412` | `1363d9bf5412` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/twl-lwjgl3 | https://github.com/ThemableWidgetLibrary/twl-lwjgl3 | `647ec3479a42` | `647ec3479a42` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/xpp3 | https://github.com/codelibs/xpp3 | `68498e761ba5` | `68498e761ba5` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/libs/xz-java | https://github.com/tukaani-project/xz-java | `6925f81244a9` | `6925f81244a9` | in sync |
| MilkDrop3/bg/bobsgameonlinejava/references/Cytopia | https://github.com/CytopiaTeam/Cytopia | `b67e255d3870` | `68161a281cc9` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/DTile | https://github.com/MagnonGames/DTile | `22a977f4e3fd` | `caf111e9181a` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/GrowTools | https://github.com/GuckTubeYT/GrowTools | `fe146b80d55f` | `0f9f8a28d2c8` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/LibreSprite | https://github.com/LibreSprite/LibreSprite | `f06050a62274` | `670c406d0796` | ahead +5 |
| MilkDrop3/bg/bobsgameonlinejava/references/OgmoEditor3-CE | https://github.com/Ogmo-Editor-3/OgmoEditor3-CE | `b2a52159ebbf` | `a8d4e4bf1549` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/Pixelorama | https://github.com/Orama-Interactive/Pixelorama | `6bba90664e7b` | `e2a4f348579f` | ahead +55 |
| MilkDrop3/bg/bobsgameonlinejava/references/PixiEditor | https://github.com/PixiEditor/PixiEditor | `d6d21b4aaf26` | `67c1e1e173e6` | ahead +11 |
| MilkDrop3/bg/bobsgameonlinejava/references/PyxleOS | https://github.com/Dakkra/PyxleOS | `624359cff5b6` | `8b40e3149f2c` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/Raylib-Examples | https://github.com/Pakz001/Raylib-Examples | `abe00d9bcccf` | `9d70bcac6b58` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/Simple-Sprite-Tile-2D | https://github.com/wmltogether/Simple-Sprite-Tile-2D | `c5ba692d6874` | `4035efc0c70b` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/SpeedEd | https://github.com/jval1972/SpeedEd | `0be20dca362a` | `dd8201c0ebba` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/Tile-Studio | https://github.com/Wiering/Tile-Studio | `d0f5d2e09a07` | `f68854c901f4` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/aseprite | https://github.com/aseprite/aseprite | `2ed0f145fbec` | `338b72cdc2b8` | ahead +7 |
| MilkDrop3/bg/bobsgameonlinejava/references/aseprite-guide | https://github.com/PandaDevOfficial/aseprite-guide | `471c8ec9539f` | `0e1172832d37` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/blockbench | https://github.com/JannisX11/blockbench | `8fe8d9d9568d` | `319fcbf433d9` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/bottled-up-tilemap | https://github.com/Dark-Peace/bottled-up-tilemap | `7a9338631c26` | `4eff242721c5` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/csprite | https://github.com/csprite/csprite | `11eca901493d` | `82e71b2c4173` | ahead +1 |
| MilkDrop3/bg/bobsgameonlinejava/references/defold | https://github.com/defold/defold | `a17be93c6c9a` | `HEAD` | diverged +?/-? |
| MilkDrop3/bg/bobsgameonlinejava/references/goxel | https://github.com/robertpelloni/bobsgameonlinejava.git | `c84ad6dc6dbf` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/grafx2 | https://github.com/robertpelloni/bobsgameonlinejava.git | `94b1babf194a` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/grafx2-dos | https://github.com/robertpelloni/bobsgameonlinejava.git | `4258bdd7dd52` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/love2d | https://github.com/robertpelloni/bobsgameonlinejava.git | `061f96fab10c` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/phaser | https://github.com/robertpelloni/bobsgameonlinejava.git | `1b8977a62fe2` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/piskel | https://github.com/robertpelloni/bobsgameonlinejava.git | `a6b9c02daefc` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/raster-master | https://github.com/robertpelloni/bobsgameonlinejava.git | `9679bafca5c5` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/retro-game-editor | https://github.com/robertpelloni/bobsgameonlinejava.git | `2a93781210a5` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/rx | https://github.com/robertpelloni/bobsgameonlinejava.git | `1bcbe90527ad` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/sprite-studio-64 | https://github.com/robertpelloni/bobsgameonlinejava.git | `ecd1b733cd3e` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/stipple-effect | https://github.com/robertpelloni/bobsgameonlinejava.git | `a47e8fa81de1` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/tactile | https://github.com/robertpelloni/bobsgameonlinejava.git | `eb98a4c7c192` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/tiled | https://github.com/robertpelloni/bobsgameonlinejava.git | `ad2c29df8ed3` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/tilemap-editor | https://github.com/robertpelloni/bobsgameonlinejava.git | `758cdbb308e6` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/tilemap-studio | https://github.com/robertpelloni/bobsgameonlinejava.git | `244378b5be0c` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameonlinejava/references/voidsprite | https://github.com/robertpelloni/bobsgameonlinejava.git | `2abe4df07977` | `22c43ae9d1de` | unreachable pin |
| MilkDrop3/bg/bobsgameweb | https://github.com/robertpelloni/bobsgameweb.git | `85ce10e97cef` | `85ce10e97cef` | in sync |
| MilkDrop3/bg/bobsgameweb/submodules/bobui | https://github.com/robertpelloni/bqt.git | `9158674f9e11` | `9158674f9e11` | in sync |
| MilkDrop3/bg/bobsgameweb/submodules/bobui/submodules/juce | https://github.com/juce-framework/JUCE | `3ba67d4585e9` | `3ba67d4585e9` | in sync |
| MilkDrop3/bg/bobsgameweb/submodules/bobui/submodules/ultimatepp | https://github.com/ultimatepp/ultimatepp | `20c352c7c9d6` | `20c352c7c9d6` | in sync |
| MilkDrop3/bg/references/ai/ControlNet | https://github.com/lllyasviel/ControlNet | `ed85cd1e25a5` | `7086bb2165cd` | ahead +1 |
| MilkDrop3/bg/references/ai/diffusers | https://github.com/huggingface/diffusers | `2d0110f8182d` | `d9eb6c0b6088` | ahead +198 |
| MilkDrop3/bg/references/ai/shap-e | https://github.com/openai/shap-e | `50131012ee11` | `432755466596` | ahead +1 |
| MilkDrop3/bg/references/ai/stable-diffusion | https://github.com/CompVis/stable-diffusion | `21f890f9da3c` | `181c6e40c96f` | ahead +1 |
| MilkDrop3/bg/references/editors/Cytopia | https://github.com/CytopiaTeam/Cytopia | `b67e255d3870` | `1792f2263387` | ahead +1 |
| MilkDrop3/bg/references/editors/DTile | https://github.com/MagnonGames/DTile | `22a977f4e3fd` | `f2606e8634da` | ahead +1 |
| MilkDrop3/bg/references/editors/GrowTools | https://github.com/GuckTubeYT/GrowTools | `fe146b80d55f` | `482206e60e1f` | ahead +1 |
| MilkDrop3/bg/references/editors/LibreSprite | https://github.com/LibreSprite/LibreSprite | `f06050a62274` | `4a7991f835ff` | ahead +5 |
| MilkDrop3/bg/references/editors/OgmoEditor3-CE | https://github.com/Ogmo-Editor-3/OgmoEditor3-CE | `b2a52159ebbf` | `0a00c7d3d732` | ahead +1 |
| MilkDrop3/bg/references/editors/Pixelorama | https://github.com/Orama-Interactive/Pixelorama | `6bba90664e7b` | `e35247aa5019` | ahead +55 |
| MilkDrop3/bg/references/editors/PixiEditor | https://github.com/PixiEditor/PixiEditor | `d6d21b4aaf26` | `f4fcdff44dfe` | ahead +11 |
| MilkDrop3/bg/references/editors/PyxleOS | https://github.com/Dakkra/PyxleOS | `624359cff5b6` | `fc8e7c486775` | ahead +1 |
| MilkDrop3/bg/references/editors/Raylib-Examples | https://github.com/Pakz001/Raylib-Examples | `abe00d9bcccf` | `2e3ba2e710e3` | ahead +1 |
| MilkDrop3/bg/references/editors/Simple-Sprite-Tile-2D | https://github.com/wmltogether/Simple-Sprite-Tile-2D | `c5ba692d6874` | `97618ed8a413` | ahead +1 |
| MilkDrop3/bg/references/editors/SpeedEd | https://github.com/jval1972/SpeedEd | `0be20dca362a` | `48f3bec6362c` | ahead +1 |
| MilkDrop3/bg/references/editors/Tile-Studio | https://github.com/Wiering/Tile-Studio | `d0f5d2e09a07` | `d619aa0b9728` | ahead +1 |
| MilkDrop3/bg/references/editors/aseprite | https://github.com/aseprite/aseprite | `2ed0f145fbec` | `e0684f421adc` | ahead +7 |
| MilkDrop3/bg/references/editors/aseprite-guide | https://github.com/PandaDevOfficial/aseprite-guide | `471c8ec9539f` | `2f62ef64e4fc` | ahead +1 |
| MilkDrop3/bg/references/editors/blockbench | https://github.com/JannisX11/blockbench | `8fe8d9d9568d` | `a97a2fa896bd` | ahead +1 |
| MilkDrop3/bg/references/editors/bottled-up-tilemap | https://github.com/Dark-Peace/bottled-up-tilemap | `7a9338631c26` | `a3c6547d40da` | ahead +1 |
| MilkDrop3/bg/references/editors/csprite | https://github.com/csprite/csprite | `11eca901493d` | `22165fb800b4` | ahead +1 |
| MilkDrop3/bg/references/editors/goxel | https://github.com/guillaumechereau/goxel | `c84ad6dc6dbf` | `ce21e1ded84a` | ahead +1 |
| MilkDrop3/bg/references/editors/grafx2 | https://github.com/miniupnp/grafx2 | `94b1babf194a` | `a4cc8d487a15` | ahead +1 |
| MilkDrop3/bg/references/editors/grafx2-dos | https://github.com/deverac/grafx2-dos | `4258bdd7dd52` | `b95bc3c926e6` | ahead +1 |
| MilkDrop3/bg/references/editors/piskel | https://github.com/piskelapp/piskel | `a6b9c02daefc` | `5f5cfa415e63` | ahead +1 |
| MilkDrop3/bg/references/editors/raster-master | https://github.com/RetroNick2020/raster-master | `9679bafca5c5` | `4bafaaff07ed` | ahead +6 |
| MilkDrop3/bg/references/editors/retro-game-editor | https://github.com/haroldo-ok/retro-game-editor | `2a93781210a5` | `f1152f1fd370` | ahead +1 |
| MilkDrop3/bg/references/editors/rx | https://github.com/cloudhead/rx | `1bcbe90527ad` | `1787499a625e` | ahead +1 |
| MilkDrop3/bg/references/editors/sprite-studio-64 | https://github.com/tstamborski/sprite-studio-64 | `ecd1b733cd3e` | `6c3dc468b235` | ahead +1 |
| MilkDrop3/bg/references/editors/stipple-effect | https://github.com/stipple-effect/stipple-effect | `a47e8fa81de1` | `a9dcc2650ace` | ahead +1 |
| MilkDrop3/bg/references/editors/tactile | https://github.com/albin-johansson/tactile | `eb98a4c7c192` | `5821f5ea11be` | ahead +1 |
| MilkDrop3/bg/references/editors/tiled | https://github.com/mapeditor/tiled | `ad2c29df8ed3` | `725057972787` | ahead +12 |
| MilkDrop3/bg/references/editors/tilemap-editor | https://github.com/blurymind/tilemap-editor | `758cdbb308e6` | `036252a41582` | ahead +1 |
| MilkDrop3/bg/references/editors/tilemap-studio | https://github.com/Rangi42/tilemap-studio | `244378b5be0c` | `3604debdaaed` | ahead +1 |
| MilkDrop3/bg/references/editors/voidsprite | https://github.com/counter185/voidsprite | `2abe4df07977` | `371b05bf77d1` | ahead +24 |
| MilkDrop3/bobmani | https://github.com/robertpelloni/bobmani.git | `8a88f848db6f` | `8a88f848db6f` | in sync |
| MilkDrop3/bobmani/Simply-Love-SM5 | git@github.com:robertpelloni/Simply-Love-SM5.git | `06a56f5f5881` | `06a56f5f5881` | in sync |
| MilkDrop3/bobmani/arrowvortex | git@github.com:robertpelloni/arrowvortex.git | `ae6a17d2ab93` | `ae6a17d2ab93` | in sync |
| MilkDrop3/bobmani/arrowvortex/lib/ddc | https://github.com/robertpelloni/ddc | `84bd10ea51da` | `84bd10ea51da` | in sync |
| MilkDrop3/bobmani/arrowvortex/lib/ddc/ddc_onset | https://github.com/robertpelloni/ddc_onset | `5d7572a12b73` | `5d7572a12b73` | in sync |
| MilkDrop3/bobmani/arrowvortex/lib/ddc/ffr-difficulty-model | https://github.com/robertpelloni/ffr-difficulty-model | `b13fe4f16ffd` | `b13fe4f16ffd` | in sync |
| MilkDrop3/bobmani/arrowvortex/odcnn | https://github.com/robertpelloni/odcnn | `454f4c72ccd5` | `454f4c72ccd5` | in sync |
| MilkDrop3/bobmani/beatoraja | git@github.com:robertpelloni/beatoraja.git | `2a0fdefce962` | `2a0fdefce962` | in sync |
| MilkDrop3/bobmani/beatoraja/lr2oraja-endlessdream | https://github.com/seraxis/lr2oraja-endlessdream | `5233be081abe` | `5233be081abe` | in sync |
| MilkDrop3/bobmani/beatoraja/lr2oraja-endlessdream/core/dependencies/jbms-parser | https://github.com/seraxis/jbms-parser | `52c5ddcb6bf9` | `52c5ddcb6bf9` | in sync |
| MilkDrop3/bobmani/beatoraja/lr2oraja-endlessdream/core/dependencies/jbmstable-parser | https://github.com/seraxis/jbmstable-parser | `205a286d4218` | `205a286d4218` | in sync |
| MilkDrop3/bobmani/bobmania | git@github.com:robertpelloni/bobmania.git | `12d83eef5c2d` | `12d83eef5c2d` | in sync |
| MilkDrop3/bobmani/bobmania/Themes/Simply-Love-SM5 | https://github.com/robertpelloni/Simply-Love-SM5.git | `e9ac235bb9f8` | `e9ac235bb9f8` | in sync |
| MilkDrop3/bobmani/ddc | git@github.com:robertpelloni/ddc.git | `84bd10ea51da` | `84bd10ea51da` | in sync |
| MilkDrop3/bobmani/ddc/ddc_onset | https://github.com/robertpelloni/ddc_onset | `5d7572a12b73` | `5d7572a12b73` | in sync |
| MilkDrop3/bobmani/ddc/ffr-difficulty-model | https://github.com/robertpelloni/ffr-difficulty-model | `b13fe4f16ffd` | `b13fe4f16ffd` | in sync |
| MilkDrop3/bobmani/ddc_onset | git@github.com:robertpelloni/ddc_onset.git | `5d7572a12b73` | `5d7572a12b73` | in sync |
| MilkDrop3/bobmani/ffr-difficulty-model | git@github.com:robertpelloni/ffr-difficulty-model.git | `b13fe4f16ffd` | `b13fe4f16ffd` | in sync |
| MilkDrop3/bobmani/itgmania | git@github.com:robertpelloni/itgmania.git | `6224251ffacb` | `6224251ffacb` | in sync |
| MilkDrop3/bobmani/itgmania/Themes/Simply-Love-SM5 | https://github.com/robertpelloni/Simply-Love-SM5.git | `e9ac235bb9f8` | `e9ac235bb9f8` | in sync |

## Notes

- Vendored mirrors under `libs/` inside bobfilez point at OFFICIAL
  upstreams we do not own (FFmpeg/FFmpeg, ImageMagick/ImageMagick,
  nicehash/NiceHashQuickMiner). Their commits cannot be pushed.
  Do not attempt it.
- `unreachable pin` rows are the actionable ones. Two such pins were
  repaired in Protocol #341 (bobbybookmarks, bobfilez_fix) after
  verifying 0 unpushed and HEAD == ancestor of origin/main.
