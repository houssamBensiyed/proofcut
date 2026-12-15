// Compile a trusted Three.js assembly into rigid draw batches, sampled at film rate.
import * as T from 'three';
import {writeFileSync, readFileSync} from 'node:fs';
import {cameraTrack} from './three-rig.mjs';
import {buildSet} from './three-set.mjs';
import {cassini} from './designs/cassini.mjs';
import {turntable} from './designs/turntable.mjs';

const {spec, camera, frames} = JSON.parse(readFileSync(0,'utf8'));
const builders = new Map([['cassini',cassini],['turntable',turntable]]);
if (spec.file || spec.textures || spec.clips?.length)
  throw Error('For GLB, texture maps or animation clips, use the browser renderer');
const builder = builders.get(spec.model);
if (spec.model && !builder) throw Error('Unknown assembly '+spec.model);
const {scene, apply} = builder ? builder(spec) : buildSet(spec,frames);
const tracked = new Set((spec.objects??[]).filter(o=>o.keys).map(o=>o.name));
const groups=new Map(), vertices=[];
scene.updateMatrixWorld(true);
scene.traverse(mesh=>{
  if (!mesh.isMesh) return;
  let pivot=scene;
  for (let o=mesh;o;o=o.parent) {
    if (o.userData.moving || tracked.has(o.name)) {pivot=o; break;}
  }
  if (!groups.has(pivot)) groups.set(pivot,[]);
  groups.get(pivot).push(mesh);
});
const batches=[];
for (const [node, meshes] of groups) {
  const first=vertices.length/14;
  for (const mesh of meshes) {
    const g=mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone();
    g.applyMatrix4(node.matrixWorld.clone().invert().multiply(mesh.matrixWorld));
    const {position:p, normal:n, uv:u}=g.attributes;
    const m=mesh.material;
    const color=m.color.clone().convertLinearToSRGB().toArray();
    for(let i=0;i<p.count;i++) vertices.push(p.getX(i),p.getY(i),p.getZ(i),
      n.getX(i),n.getY(i),n.getZ(i),u.getX(i),u.getY(i),mesh.userData.mat??9,
      ...color,m.roughness??0.5,m.metalness??0);
  }
  batches.push([first,vertices.length/14-first]);
}
if (!vertices.length || !vertices.every(Number.isFinite)) throw Error('Empty or invalid geometry');
const cam = new T.PerspectiveCamera(38,16/9,camera.near??.01,camera.far??1000);
if (!(cam.near>0 && cam.far>cam.near)) throw Error('Invalid camera planes');
const uniforms={focus:{},aperture:{},maxblur:{}};
const cuts=camera.cuts??[{frame:0,keys:camera.keys}];
const samples=[];
for(const [j,cut] of cuts.entries()){
  const count=(cuts[j+1]?.frame??frames)-cut.frame;
  if(cut.frame!==samples.length || !Number.isInteger(count) || count<1 ||
     cut.keys.at(-1).frame>=count) throw Error('Invalid cut length or local key');
  const track=cameraTrack(cut.keys);
  for(let i=0;i<count;i++){
    const t=i/Math.max(1,count-1), s=cut.glide ? .58*t+.42*t*t*(3-2*t):t;
    track(cam,uniforms,s*(count-1));
    const [a,b]=cut.roll??[0,0];
    cam.rotateZ(T.MathUtils.degToRad(T.MathUtils.lerp(a,b,s)));
    cam.updateMatrixWorld();
    apply(samples.length);
    scene.updateMatrixWorld(true);
    samples.push([cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse).elements,
      cam.position.toArray(),Array.from(groups.keys(),n=>n.matrixWorld.toArray())]);
  }
}
writeFileSync('mesh.raw',Buffer.from(new Float32Array(vertices).buffer));
writeFileSync('tracks.json',JSON.stringify({samples,batches}));
