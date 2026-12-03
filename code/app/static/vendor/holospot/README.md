# Holo Spot renderer

`engine.js` bundles the official [Holo Spot](https://github.com/dmitrykurash/holospot/tree/7ca9873f7834c4952df628fb26b85c78d9639c1d) distribution at revision `7ca9873f7834c4952df628fb26b85c78d9639c1d` and [Three.js 0.187.0](https://github.com/mrdoob/three.js/tree/r187). It was built as a browser ES module with esbuild 0.25.0. See the accompanying MIT notices.

The bundle exports `Holo` from the upstream `dist/holo.js` and `Mesh`, `MeshBasicMaterial`, `PerspectiveCamera`, `PlaneGeometry`, `Scene`, and `WebGLRenderer` from Three.js. BharatOS loads it on demand for the scheme cards. The selected Gilded Vortex material uses no external texture maps.
