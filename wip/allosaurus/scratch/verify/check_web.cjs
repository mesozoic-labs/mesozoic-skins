// Load an exported .glb in Chromium with three.js, as a website visitor does, measure it and take pictures.
//   node check_web.cjs MODEL.glb OUT_PREFIX [SPECIES_FOLDER]
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const [model, out] = process.argv.slice(2);
const three = "/home/user/website/node_modules/three/";
const page_ = `<!doctype html><html><body style="margin:0;background:#dfe5ea"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(innerWidth, innerHeight); document.body.appendChild(renderer.domElement);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xdfe5ea);
scene.add(new THREE.HemisphereLight(0xffffff, 0x8d8478, 2.2));
const sun = new THREE.DirectionalLight(0xfff2dd, 2.6); sun.position.set(4, 8, 6); scene.add(sun);
const camera = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, 0.001, 1000);
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
try {
  const gltf = await loader.loadAsync("/model.glb"); scene.add(gltf.scene); gltf.scene.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(gltf.scene, true), size = box.getSize(new THREE.Vector3()), middle = box.getCenter(new THREE.Vector3());
  const parts = [];
  gltf.scene.traverse((o) => { if (o.isMesh) { const m = o.material, g = o.geometry; parts.push({ name: o.name, triangles: (g.index ? g.index.count : g.attributes.position.count) / 3, map: m.map ? [m.map.image.width, m.map.image.height] : null, roughness: m.roughness, metalness: m.metalness, opacity: m.opacity, side: m.side }); } });
  const reach = Math.max(size.x, size.y, size.z);
  const views = { side: [0, 0.1, 1.9], front: [1.35, 0.35, 1.1], back: [-1.35, 0.4, -1.1], above: [0.001, 2.0, 0.25], below: [0.4, -1.3, 1.1] };
  window.show = (name, near = 0.62) => { const [x, y, z] = views[name]; camera.position.set(middle.x + x * reach * near, middle.y + y * reach * near, middle.z + z * reach * near); camera.lookAt(middle); renderer.render(scene, camera); };
  window.face = (at, from) => { camera.position.set(...from); camera.lookAt(...at); renderer.render(scene, camera); };
  window.facts = { size: size.toArray(), low: box.min.toArray(), parts };
} catch (error) { window.facts = { error: String(error) }; }
</script></body></html>`;
const types = { ".js": "text/javascript", ".glb": "model/gltf-binary", ".html": "text/html", ".wasm": "application/wasm" };
const server = http.createServer((request, answer) => {
  const url = request.url.split("?")[0];
  if (url === "/") { answer.writeHead(200, { "content-type": "text/html" }); return answer.end(page_); }
  const file = url === "/model.glb" ? model : url.startsWith("/three/") ? path.join(three, path.normalize(url.slice(7)).replace(/^(\.\.[/\\])+/, "")) : null;
  if (!file || !fs.existsSync(file)) { answer.writeHead(404); return answer.end(); }
  answer.writeHead(200, { "content-type": types[path.extname(file)] || "application/octet-stream" }); fs.createReadStream(file).pipe(answer);
});
server.listen(0, "127.0.0.1", async () => {
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const tab = await browser.newPage({ viewport: { width: 1100, height: 700 } });
  const messages = []; tab.on("console", (m) => { if (["error", "warning"].includes(m.type())) messages.push(m.text()); }); tab.on("pageerror", (e) => messages.push(String(e)));
  const start = Date.now();
  await tab.goto(`http://127.0.0.1:${server.address().port}/`);
  await tab.waitForFunction("window.facts", null, { timeout: 120000 });
  const facts = await tab.evaluate("window.facts");
  console.log(JSON.stringify({ file: path.basename(model), bytes: fs.statSync(model).size, seconds: (Date.now() - start) / 1000, ...facts }, null, 1));
  if (!facts.error) for (const name of ["side", "front", "back", "above", "below"]) { await tab.evaluate(`window.show("${name}")`); await tab.screenshot({ path: `${out}_${name}.png` }); }
  const known = messages.filter((m) => !/GPU stall|swiftshader|software/i.test(m));
  console.log(known.length ? `messages of the browser:\n${known.join("\n")}` : "the browser has nothing to complain about");
  await browser.close(); server.close(); process.exit(facts.error ? 1 : 0);
});
