// Draw a .glb once with both sides of each triangle and once with front sides only, from many places, and compare.
//   node sides.cjs MODEL.glb OUT_PREFIX
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const [model, out] = process.argv.slice(2);
const three = "/home/user/website/node_modules/three/";
const page_ = `<!doctype html><html><body style="margin:0;background:#dfe5ea"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setSize(innerWidth, innerHeight); document.body.appendChild(renderer.domElement);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xdfe5ea);
scene.add(new THREE.HemisphereLight(0xffffff, 0x8d8478, 2.2));
const sun = new THREE.DirectionalLight(0xfff2dd, 2.6); sun.position.set(4, 8, 6); scene.add(sun);
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
try {
  const gltf = await loader.loadAsync("/model.glb"); scene.add(gltf.scene); gltf.scene.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(gltf.scene, true), size = box.getSize(new THREE.Vector3()), middle = box.getCenter(new THREE.Vector3());
  const reach = Math.max(size.x, size.y, size.z), materials = [];
  const camera = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, 0.0008 * reach, 20 * reach);
  gltf.scene.traverse((o) => { if (o.isMesh) materials.push(o.material); });
  const w = innerWidth, h = innerHeight, gl = renderer.getContext();
  const draw = (side) => { for (const m of materials) { m.side = side; m.needsUpdate = true; } renderer.render(scene, camera); const p = new Uint8Array(4 * w * h); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, p); return p; };
  window.see = (view) => {
    // view: a point as shares of the box, a direction, a distance as a share of the length.
    const [at, from, far] = view, look = new THREE.Vector3(box.min.x + at[0] * size.x, box.min.y + at[1] * size.y, box.min.z + at[2] * size.z);
    camera.position.copy(look).add(new THREE.Vector3(...from).normalize().multiplyScalar(far * reach)); camera.lookAt(look);
    const both = draw(THREE.DoubleSide), front = draw(THREE.FrontSide); let count = 0, strong = 0, bare = 0;
    for (let i = 0; i < both.length; i += 4) {
      const d = Math.max(Math.abs(both[i] - front[i]), Math.abs(both[i + 1] - front[i + 1]), Math.abs(both[i + 2] - front[i + 2]));
      if (d > 6) { count++; if (d > 40) strong++; if (front[i] > 200 && front[i + 1] > 205 && front[i + 2] > 210 && !(both[i] > 200 && both[i + 1] > 205 && both[i + 2] > 210)) bare++; }
    }
    return { count, strong, bare };
  };
  window.only = (front) => draw(front ? THREE.FrontSide : THREE.DoubleSide) && 0;
  window.facts = { size: size.toArray() };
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
  const tab = await browser.newPage({ viewport: { width: 900, height: 600 } });
  tab.on("pageerror", (e) => console.log(String(e)));
  await tab.goto(`http://127.0.0.1:${server.address().port}/`);
  await tab.waitForFunction("window.facts", null, { timeout: 120000 });
  console.log(JSON.stringify(await tab.evaluate("window.facts")));
  const ways = { left: [0, 0.1, -1], right: [0, 0.1, 1], front: [1, 0.15, 0.3], rear: [-1, 0.2, -0.3], above: [0.05, 1, 0.1], below: [0.2, -1, 0.15], low: [0.6, -0.5, 0.7] };
  const seen = [];
  for (const [name, way] of Object.entries(ways)) {
    seen.push([`${name}_whole`, [[0.5, 0.5, 0.5], way, 1.7]]);
    for (const x of [0.1, 0.35, 0.6, 0.85]) seen.push([`${name}_${x}`, [[x, 0.55, 0.5], way, 0.55]]);
  }
  const found = [];
  for (const [name, view] of seen) found.push([name, view, await tab.evaluate(`window.see(${JSON.stringify(view)})`)]);
  found.sort((a, b) => b[2].count - a[2].count);
  for (const [name, , r] of found.slice(0, 12)) console.log(name.padEnd(14), `differ ${r.count}, strongly ${r.strong}, the background shows ${r.bare}`);
  console.log("all views together:", found.reduce((s, f) => s + f[2].count, 0), "of", found.length * 900 * 600, "pixels; background shows", found.reduce((s, f) => s + f[2].bare, 0));
  for (const [name, view] of found.slice(0, 3)) {
    await tab.evaluate(`window.see(${JSON.stringify(view)})`);
    await tab.evaluate("window.only(false)"); await tab.screenshot({ path: `${out}_${name}_both.png` });
    await tab.evaluate("window.only(true)"); await tab.screenshot({ path: `${out}_${name}_front.png` });
  }
  await browser.close(); server.close(); process.exit(0);
});
