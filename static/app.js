document.documentElement.classList.add("can-reveal");

const loader = document.querySelector(".loader");
if (loader) {
  const number = loader.querySelector("strong");
  let value = 0;
  const timer = setInterval(() => {
    value += 7;
    number.textContent = String(Math.min(value, 100)).padStart(3, "0");
    if (value >= 100) {
      clearInterval(timer);
      loader.classList.add("done");
    }
  }, 48);
}

const revealItems = document.querySelectorAll("[data-reveal]");
const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) entry.target.classList.add("is-visible");
    });
  },
  { threshold: 0.14 }
);
revealItems.forEach((item, index) => {
  item.style.setProperty("--delay", `${Math.min(index * 65, 420)}ms`);
  observer.observe(item);
});
setTimeout(() => revealItems.forEach((item) => item.classList.add("is-visible")), 900);

function startMatterScene() {
  const canvas = document.querySelector("#matterCanvas");
  if (!canvas || !window.THREE) return;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(46, 1, 0.1, 100);
  camera.position.set(0, 0.2, 6.4);

  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  const group = new THREE.Group();
  scene.add(group);

  const green = new THREE.MeshStandardMaterial({ color: 0x96ff7a, emissive: 0x173b14, roughness: 0.18, metalness: 0.55 });
  const blue = new THREE.MeshStandardMaterial({ color: 0x4da4ff, emissive: 0x071a34, roughness: 0.22, metalness: 0.62 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x101721, roughness: 0.32, metalness: 0.72 });

  for (let index = 0; index < 22; index += 1) {
    const geometry = index % 3 === 0 ? new THREE.IcosahedronGeometry(0.32, 1) : new THREE.SphereGeometry(0.2 + (index % 4) * 0.035, 24, 24);
    const mesh = new THREE.Mesh(geometry, index % 2 ? green : blue);
    const angle = (index / 22) * Math.PI * 2;
    mesh.position.set(Math.cos(angle) * (1.7 + (index % 5) * 0.17), Math.sin(index * 1.37) * 1.08, Math.sin(angle) * 1.55);
    group.add(mesh);
  }

  const core = new THREE.Mesh(new THREE.TorusKnotGeometry(0.92, 0.18, 120, 14), dark);
  group.add(core);

  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.35, 0.018, 12, 140), green);
  ring.rotation.x = Math.PI / 2.6;
  group.add(ring);

  scene.add(new THREE.AmbientLight(0xffffff, 0.45));
  const light = new THREE.PointLight(0x96ff7a, 2.8, 9);
  light.position.set(2, 3, 4);
  scene.add(light);

  function resize() {
    const rect = canvas.parentElement.getBoundingClientRect();
    const size = Math.max(310, Math.min(rect.width, rect.height || rect.width));
    renderer.setSize(size, size, false);
    camera.aspect = 1;
    camera.updateProjectionMatrix();
  }
  resize();
  window.addEventListener("resize", resize);

  function animate(time) {
    const t = time * 0.001;
    group.rotation.y = t * 0.32;
    group.rotation.x = Math.sin(t * 0.36) * 0.22;
    core.rotation.x = t * 0.72;
    core.rotation.y = -t * 0.58;
    ring.rotation.z = t * 0.9;
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
}

startMatterScene();

document.querySelectorAll(".deal-list article, .auth-card, .stage-preview article").forEach((card) => {
  card.addEventListener("pointermove", (event) => {
    const rect = card.getBoundingClientRect();
    card.style.setProperty("--x", `${((event.clientX - rect.left) / rect.width) * 100}%`);
    card.style.setProperty("--y", `${((event.clientY - rect.top) / rect.height) * 100}%`);
  });
});
