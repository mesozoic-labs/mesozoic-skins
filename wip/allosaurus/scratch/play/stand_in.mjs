// Makes a stand-in for trials: an animal of the playground at another size. Never for a commit.
//   node stand_in.mjs PLAYGROUND FROM TO SHARE PLACE
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
const [root, from, to, share, place] = process.argv.slice(2), s = Number(share), read = name => JSON.parse(readFileSync(`${root}/walkers/${from}/${name}`, 'utf8'));
const file = readFileSync(`${root}/walkers/${from}/model.glb`), long = file.readUInt32LE(12), json = JSON.parse(file.toString('utf8', 20, 20 + long));
const node = json.nodes.find(({name}) => name === 'model');
node.scale = [s, s, s];
let text = Buffer.from(JSON.stringify(json)); text = Buffer.concat([text, Buffer.alloc(-text.length & 3, ' ')]);
const rest = file.subarray(20 + long), head = Buffer.alloc(20);
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + text.length + rest.length, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16);
const out = `${root}/walkers/${to}`; mkdirSync(out, {recursive: true}); writeFileSync(`${out}/model.glb`, Buffer.concat([head, text, rest]));
const {size, reach, head: skull, walk, bodies} = read('measured.json'), by = (o, f = s) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, Number((v * f).toFixed(4))]));
writeFileSync(`${out}/measured.json`, JSON.stringify({size: by(size), reach: by(reach), head: by(skull), walk: {length: Number((walk.length * s).toFixed(4)), seconds: walk.seconds}, bodies: bodies.map(({name, mass, centre}) => ({name, mass: Number((mass * s ** 3).toFixed(3)), centre: centre.map(v => Number((v * s).toFixed(4)))}))}, null, 1));
const about = read('about.json'), view = v => ({...v, far: Number((v.far * s).toFixed(2)), up: Number((v.up * s).toFixed(2)), ahead: Number((v.ahead * s).toFixed(2))});
writeFileSync(`${out}/about.json`, JSON.stringify({...about, name: 'Trial', short: undefined, species: 'Stand-in for trials', order: 9, place, facts: `${((size.front - size.back) * s).toFixed(1)} m long, a stand-in`, picture: 'Stand-in for trials.', sinks: Number((about.sinks * s).toFixed(3)), view: view(about.view), tall: view(about.tall), nearest: Number((about.nearest * s).toFixed(2))}, null, 2));
