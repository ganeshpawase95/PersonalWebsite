/**
 * Lazy-loaded Three.js futuristic developer core for the Hero section.
 * Falls back gracefully to the CSS 3D orb when WebGL is unavailable or reduced motion is preferred.
 */
import * as THREE from "../vendor/three.module.min.js";

function createGPEmblemTexture(theme = "dark") {
  const size = 512;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  const light = theme === "light";

  ctx.clearRect(0, 0, size, size);

  // Subtle glowing badge disc behind GP for unmistakable readability in both themes
  const discGrad = ctx.createRadialGradient(size / 2, size / 2 - 24, 24, size / 2, size / 2, 168);
  if (light) {
    discGrad.addColorStop(0, "rgba(255, 255, 255, 0.96)");
    discGrad.addColorStop(0.75, "rgba(240, 239, 255, 0.88)");
    discGrad.addColorStop(1, "rgba(109, 40, 217, 0.08)");
  } else {
    discGrad.addColorStop(0, "rgba(23, 23, 44, 0.9)");
    discGrad.addColorStop(0.72, "rgba(16, 16, 32, 0.72)");
    discGrad.addColorStop(1, "rgba(139, 92, 246, 0.0)");
  }
  ctx.beginPath();
  ctx.arc(size / 2, size / 2, 154, 0, Math.PI * 2);
  ctx.fillStyle = discGrad;
  ctx.fill();

  const ringGrad = ctx.createLinearGradient(110, 110, size - 110, size - 110);
  ringGrad.addColorStop(0, light ? "#6D28D9" : "#8B5CF6");
  ringGrad.addColorStop(1, light ? "#0891B2" : "#22D3EE");
  ctx.lineWidth = 6;
  ctx.strokeStyle = ringGrad;
  ctx.globalAlpha = light ? 0.85 : 0.7;
  ctx.beginPath();
  ctx.arc(size / 2, size / 2, 146, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 1;

  const grad = ctx.createLinearGradient(120, 140, size - 120, size - 140);
  if (light) {
    grad.addColorStop(0, "#4C1D95");
    grad.addColorStop(0.5, "#6D28D9");
    grad.addColorStop(1, "#0891B2");
  } else {
    grad.addColorStop(0, "#F5F5FF");
    grad.addColorStop(0.5, "#C4B5FD");
    grad.addColorStop(1, "#22D3EE");
  }

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.shadowColor = light ? "rgba(109, 40, 217, 0.25)" : "rgba(34, 211, 238, 0.6)";
  ctx.shadowBlur = light ? 16 : 26;
  ctx.fillStyle = grad;
  ctx.font = "700 148px 'Space Grotesk', system-ui, sans-serif";
  ctx.fillText("GP", size / 2, size / 2 + 6);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

function hasWebGL() {
  try {
    const test = document.createElement("canvas");
    return !!(
      window.WebGLRenderingContext &&
      (test.getContext("webgl2") || test.getContext("webgl"))
    );
  } catch {
    return false;
  }
}

export function initHeroScene(stageEl, canvasEl) {
  if (!stageEl || !canvasEl) return null;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return null;
  if (!hasWebGL()) return null;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas: canvasEl,
      antialias: true,
      alpha: true,
      powerPreference: "high-performance",
    });
  } catch {
    return null;
  }

  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
  camera.position.set(0, 0, 7.2);

  // Lighting setup (theme-aware)
  const ambient = new THREE.AmbientLight(0xc4b5fd, 0.65);
  scene.add(ambient);

  const keyLight = new THREE.PointLight(0x8b5cf6, 18, 22);
  keyLight.position.set(-4.2, 3.2, 4.2);
  scene.add(keyLight);

  const rimLight = new THREE.PointLight(0x22d3ee, 16, 22);
  rimLight.position.set(4.5, -2.5, 3.6);
  scene.add(rimLight);

  const fillLight = new THREE.DirectionalLight(0x6366f1, 1.4);
  fillLight.position.set(0, 4, -3);
  scene.add(fillLight);

  // Central master group
  const rootGroup = new THREE.Group();
  scene.add(rootGroup);

  // Subtle outer wireframe torus knot framing the GP core
  const innerGeo = new THREE.TorusKnotGeometry(1.12, 0.16, 96, 12, 2, 3);
  const innerMat = new THREE.MeshStandardMaterial({
    color: 0x6366f1,
    emissive: 0x4c1d95,
    emissiveIntensity: 0.35,
    metalness: 0.85,
    roughness: 0.22,
    wireframe: true,
    transparent: true,
    opacity: 0.28,
  });
  const innerMesh = new THREE.Mesh(innerGeo, innerMat);
  rootGroup.add(innerMesh);

  // Outer translucent faceted glass shell
  const shellGeo = new THREE.IcosahedronGeometry(1.56, 1);
  const shellMat = new THREE.MeshPhysicalMaterial({
    color: 0x8b5cf6,
    metalness: 0.12,
    roughness: 0.14,
    transmission: 0.65,
    thickness: 1.2,
    transparent: true,
    opacity: 0.24,
    clearcoat: 1,
    clearcoatRoughness: 0.1,
  });
  const shellMesh = new THREE.Mesh(shellGeo, shellMat);
  rootGroup.add(shellMesh);

  // Crisp wireframe edge overlay for geometric precision
  const edgesGeo = new THREE.EdgesGeometry(shellGeo);
  const edgesMat = new THREE.LineBasicMaterial({
    color: 0x22d3ee,
    transparent: true,
    opacity: 0.42,
  });
  const edgesLine = new THREE.LineSegments(edgesGeo, edgesMat);
  edgesLine.scale.setScalar(1.01);
  rootGroup.add(edgesLine);

  // Center GP emblem sprite (always sharp and legible)
  let gpTex = createGPEmblemTexture(document.documentElement.dataset.theme || "dark");
  const gpMat = new THREE.SpriteMaterial({
    map: gpTex,
    transparent: true,
    depthTest: false,
    depthWrite: false,
  });
  const gpSprite = new THREE.Sprite(gpMat);
  gpSprite.scale.set(1.9, 1.9, 1);
  gpSprite.renderOrder = 20;
  rootGroup.add(gpSprite);

  // 3 tilted orbital rings with glowing satellites
  const ringConfigs = [
    { radius: 2.15, tube: 0.016, color: 0x8b5cf6, rx: 1.15, ry: 0.25, speed: 0.32 },
    { radius: 2.52, tube: 0.013, color: 0x22d3ee, rx: -0.95, ry: 0.6, speed: -0.22 },
    { radius: 2.86, tube: 0.011, color: 0x6366f1, rx: 0.45, ry: -1.1, speed: 0.18 },
  ];

  const rings = [];
  const nodeGeo = new THREE.SphereGeometry(0.085, 16, 16);
  const ringDisposables = [nodeGeo];

  ringConfigs.forEach((cfg, idx) => {
    const group = new THREE.Group();
    group.rotation.set(cfg.rx, cfg.ry, 0);

    const torusGeo = new THREE.TorusGeometry(cfg.radius, cfg.tube, 12, 96);
    const torusMat = new THREE.MeshBasicMaterial({
      color: cfg.color,
      transparent: true,
      opacity: 0.55,
    });
    const torus = new THREE.Mesh(torusGeo, torusMat);
    group.add(torus);
    ringDisposables.push(torusGeo, torusMat);

    // Add 2-3 glowing orbiting nodes per ring
    const count = idx === 0 ? 3 : 2;
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2;
      const nMat = new THREE.MeshStandardMaterial({
        color: cfg.color,
        emissive: cfg.color,
        emissiveIntensity: 1.4,
        metalness: 0.3,
        roughness: 0.2,
      });
      const node = new THREE.Mesh(nodeGeo, nMat);
      node.position.set(Math.cos(angle) * cfg.radius, Math.sin(angle) * cfg.radius, 0);
      group.add(node);
      ringDisposables.push(nMat);
    }

    rootGroup.add(group);
    rings.push({ group, speed: cfg.speed });
  });

  // Subtle starfield dust particles
  const pCount = 90;
  const pPos = new Float32Array(pCount * 3);
  for (let i = 0; i < pCount; i++) {
    const r = 2.6 + Math.random() * 2.4;
    const theta = Math.random() * Math.PI * 2;
    const phi = Math.acos(2 * Math.random() - 1);
    pPos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
    pPos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
    pPos[i * 3 + 2] = r * Math.cos(phi);
  }
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
  const pMat = new THREE.PointsMaterial({
    color: 0xa78bfa,
    size: 0.045,
    transparent: true,
    opacity: 0.65,
  });
  const particles = new THREE.Points(pGeo, pMat);
  scene.add(particles);

  function applyTheme(theme) {
    const light = theme === "light";
    ambient.color.setHex(light ? 0xf5f3ff : 0xc4b5fd);
    ambient.intensity = light ? 1.2 : 0.65;
    keyLight.color.setHex(light ? 0x6d28d9 : 0x8b5cf6);
    keyLight.intensity = light ? 11 : 18;
    rimLight.color.setHex(light ? 0x0891b2 : 0x22d3ee);
    rimLight.intensity = light ? 11 : 16;
    innerMat.opacity = light ? 0.16 : 0.28;
    shellMat.color.setHex(light ? 0x8b5cf6 : 0x8b5cf6);
    shellMat.opacity = light ? 0.18 : 0.24;
    edgesMat.color.setHex(light ? 0x6d28d9 : 0x22d3ee);
    edgesMat.opacity = light ? 0.34 : 0.42;
    pMat.color.setHex(light ? 0x6d28d9 : 0xa78bfa);
    pMat.opacity = light ? 0.45 : 0.65;

    const nextTex = createGPEmblemTexture(light ? "light" : "dark");
    gpMat.map = nextTex;
    gpMat.needsUpdate = true;
    gpTex.dispose();
    gpTex = nextTex;
  }
  applyTheme(document.documentElement.dataset.theme || "dark");

  const onThemeChange = (e) => applyTheme(e.detail?.theme || document.documentElement.dataset.theme);
  document.addEventListener("gp:theme-change", onThemeChange);

  // Resize handling
  function resize() {
    const rect = stageEl.getBoundingClientRect();
    const w = Math.max(rect.width, 200);
    const h = Math.max(rect.height, 200);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  resize();
  const ro = new ResizeObserver(resize);
  ro.observe(stageEl);

  // Pointer parallax & hover pulse
  let targetX = 0;
  let targetY = 0;
  let hovering = false;

  const onPointerMove = (e) => {
    const nx = (e.clientX / window.innerWidth) * 2 - 1;
    const ny = (e.clientY / window.innerHeight) * 2 - 1;
    targetX = nx * 0.42;
    targetY = ny * 0.28;
  };
  const onEnter = () => { hovering = true; };
  const onLeave = () => { hovering = false; };

  if (matchMedia("(hover: hover)").matches) {
    window.addEventListener("pointermove", onPointerMove, { passive: true });
    stageEl.addEventListener("pointerenter", onEnter);
    stageEl.addEventListener("pointerleave", onLeave);
  }

  // Visibility & offscreen pausing
  let rafId = 0;
  let inView = true;
  let tabVisible = !document.hidden;
  let running = false;
  let lastTime = performance.now();
  let elapsed = 0;

  function renderFrame(now) {
    if (!running) return;
    rafId = requestAnimationFrame(renderFrame);
    const dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;
    elapsed += dt;

    // Gentle core rotations
    innerMesh.rotation.x += dt * 0.28;
    innerMesh.rotation.y += dt * 0.42;
    shellMesh.rotation.y -= dt * 0.16;
    shellMesh.rotation.x += dt * 0.09;
    edgesLine.rotation.copy(shellMesh.rotation);

    const scaleTarget = hovering ? 1.08 : 1.0 + Math.sin(elapsed * 1.4) * 0.025;
    shellMesh.scale.lerp(new THREE.Vector3(scaleTarget, scaleTarget, scaleTarget), 0.08);
    edgesLine.scale.copy(shellMesh.scale).multiplyScalar(1.01);

    // Orbital rings
    rings.forEach((r) => {
      r.group.rotation.z += dt * r.speed;
    });
    particles.rotation.y += dt * 0.04;

    // Smooth parallax follow
    rootGroup.rotation.y += (targetX - rootGroup.rotation.y) * 0.06;
    rootGroup.rotation.x += (targetY - rootGroup.rotation.x) * 0.06;
    rootGroup.position.y = Math.sin(elapsed * 1.1) * 0.09;

    renderer.render(scene, camera);
  }

  function syncLoop() {
    const shouldRun = inView && tabVisible;
    if (shouldRun && !running) {
      running = true;
      lastTime = performance.now();
      rafId = requestAnimationFrame(renderFrame);
    } else if (!shouldRun && running) {
      running = false;
      cancelAnimationFrame(rafId);
    }
  }

  const io = new IntersectionObserver(
    (entries) => {
      inView = entries[0]?.isIntersecting ?? true;
      syncLoop();
    },
    { threshold: 0.05 }
  );
  io.observe(stageEl);

  const onVis = () => {
    tabVisible = !document.hidden;
    syncLoop();
  };
  document.addEventListener("visibilitychange", onVis);

  // Reveal WebGL canvas cleanly
  stageEl.classList.add("is-webgl");
  syncLoop();

  function dispose() {
    running = false;
    cancelAnimationFrame(rafId);
    ro.disconnect();
    io.disconnect();
    document.removeEventListener("visibilitychange", onVis);
    document.removeEventListener("gp:theme-change", onThemeChange);
    window.removeEventListener("pointermove", onPointerMove);
    stageEl.removeEventListener("pointerenter", onEnter);
    stageEl.removeEventListener("pointerleave", onLeave);
    innerGeo.dispose();
    innerMat.dispose();
    shellGeo.dispose();
    shellMat.dispose();
    edgesGeo.dispose();
    edgesMat.dispose();
    gpTex.dispose();
    gpMat.dispose();
    pGeo.dispose();
    pMat.dispose();
    ringDisposables.forEach((d) => d.dispose());
    renderer.dispose();
  }

  window.addEventListener("pagehide", dispose, { once: true });
  return { dispose, applyTheme };
}
