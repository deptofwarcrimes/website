# Ocean prototype

Standalone snapshot of the oil dashboard for visual evaluation. It does not update automatically and must not be used as the current data source. The water is an original procedural shader inspired by vgpu's ocean examples; it is not an FFT simulation and does not depict measured sea conditions. The existing 2D map remains the fallback.

The compiled `ocean.js` includes vgpu 0.6.0 (MIT; see VGPU-LICENSE.txt). To rebuild, install `vgpu@0.6.0` and `esbuild` in a Node project, place `ocean-source.js` and `shader.json` alongside each other, then bundle with `esbuild ocean-source.js --bundle --format=esm --minify --outfile=ocean.js`. When editing `ocean.wgsl`, regenerate shader.json with `prepareShader` from `@vgpu/wgsl/prepare` first.
