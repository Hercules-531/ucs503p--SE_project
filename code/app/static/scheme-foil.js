async function createFoil() {
  const canvas = document.createElement("canvas");
  const context = canvas.getContext("webgl2", { alpha: false, powerPreference: "low-power" });
  if (!context) return null;

  canvas.className = "scheme-card-foil";
  canvas.setAttribute("aria-hidden", "true");
  let renderer;
  let holo;
  let geometry;
  let material;

  function dispose() {
    holo?.dispose();
    geometry?.dispose();
    material?.dispose();
    renderer?.dispose();
  }

  try {
    const { Holo, Mesh, MeshBasicMaterial, PerspectiveCamera, PlaneGeometry, Scene, WebGLRenderer } =
      await import("./vendor/holospot/engine.js");
    renderer = new WebGLRenderer({ canvas, context });
    renderer.setPixelRatio(1);
    renderer.setSize(128, 128, false);
    const scene = new Scene();
    const camera = new PerspectiveCamera(28, 1, 0.1, 20);
    camera.position.z = 4;
    geometry = new PlaneGeometry(5, 5);
    material = new MeshBasicMaterial();
    const surface = new Mesh(geometry, material);
    scene.add(surface);

    holo = new Holo(renderer, {
      quality: "low",
      compose: "replace",
      background: "black",
      settings: {
        "bump.map": "",
        "dof.on": false,
        "grain.on": false,
        "display.wideGamut": false,
      },
    });
    const foil = holo.apply(surface, {
      material: "vortex",
      look: "card",
      sizeMm: 165,
      settings: {
        "vortex.centre": { x: .22, y: -.15 },
        "vortex.swirl": 24,
        "vortex.depth": 85,
        "vortex.tintFloor": .52,
        "vortex.bands": 36,
      },
    });
    await foil.ready;

    let lastWidth;
    let lastHeight;
    return {
      canvas,
      dispose,
      draw(width, height, x, y) {
        if (width !== lastWidth || height !== lastHeight) {
          const scale = Math.min(1, 500 / Math.max(width, height));
          renderer.setSize(Math.round(width * scale), Math.round(height * scale), false);
          camera.aspect = width / height;
          camera.updateProjectionMatrix();
          lastWidth = width;
          lastHeight = height;
        }
        surface.rotation.set(.1 - y * .23, -.16 + x * .27, 0);
        holo.render(scene, camera, { still: true });
        return holo.errors.length === 0;
      },
    };
  } catch {
    dispose();
    return null;
  }
}

const grid = document.querySelector(".scheme-grid");
const foilMotion = window.matchMedia(
  "(any-hover: hover) and (any-pointer: fine) and (prefers-reduced-motion: no-preference)"
);

if (grid) {
  let activeCard;
  let pointer;
  let foil;
  let loading;
  let frame = 0;

  function clearCard() {
    cancelAnimationFrame(frame);
    frame = 0;
    activeCard?.style.removeProperty("transform");
    activeCard = null;
    foil?.canvas.remove();
  }

  function disableFoil() {
    clearCard();
    foil?.dispose();
    foil = null;
  }

  function drawCard() {
    frame = 0;
    const bounds = activeCard.getBoundingClientRect();
    const x = Math.min(1, Math.max(-1, (pointer.x - bounds.left) / bounds.width * 2 - 1));
    const y = Math.min(1, Math.max(-1, (pointer.y - bounds.top) / bounds.height * 2 - 1));
    try {
      if (!foil.draw(activeCard.clientWidth, activeCard.clientHeight, x, y)) {
        disableFoil();
        return;
      }
      if (foil.canvas.parentElement !== activeCard) activeCard.prepend(foil.canvas);
      activeCard.style.transform =
        `perspective(920px) translateY(-3px) rotateX(${-y * 2.8}deg) rotateY(${x * 3.4}deg)`;
    } catch {
      disableFoil();
    }
  }

  function scheduleDraw() {
    if (foil && activeCard && foilMotion.matches && !frame) {
      frame = requestAnimationFrame(drawCard);
    }
  }

  grid.addEventListener("pointermove", (event) => {
    if (!foilMotion.matches || event.pointerType === "touch") return;
    const card = event.target.closest(".scheme-card");
    if (activeCard !== card) clearCard();
    if (!card) return;
    activeCard = card;
    pointer = { x: event.clientX, y: event.clientY };
    loading ??= createFoil().catch(() => null).then((created) => {
      foil = created;
      foil?.canvas.addEventListener("webglcontextlost", disableFoil);
      scheduleDraw();
    });
    scheduleDraw();
  }, { passive: true });

  grid.addEventListener("pointerleave", clearCard);
  grid.addEventListener("pointercancel", clearCard);
  foilMotion.addEventListener("change", clearCard);
  window.addEventListener("pagehide", clearCard);
}
