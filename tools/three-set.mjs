// Small measured sets can be authored as editable solids. Use GLB for complex rigs.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

function triple(values, label) {
  if (!Array.isArray(values) || values.length !== 3 || !values.every(Number.isFinite))
    throw new Error('Expected three coordinates for ' + label);
  return new THREE.Vector3(...values);
}

function solid(spec) {
  const positive = n => Number.isFinite(n) && n>0;
  if (spec.shape==='lathe') {
    if (!Array.isArray(spec.profile) || spec.profile.length < 2 ||
        !spec.profile.every(pair=>Array.isArray(pair) && pair.length===2 &&
           pair.every(Number.isFinite) && pair[0]>=0)) throw Error('Use a radius and height profile');
    return new THREE.LatheGeometry(spec.profile.map(p=>new THREE.Vector2(...p)),96);
  }
  if (spec.shape==='tube') {
    if (!positive(spec.radius) || !Array.isArray(spec.path) || spec.path.length<2)
      throw Error('A tube needs a radius and at least two points');
    const points=spec.path.map(pt=>triple(pt,spec.name));
    if (points.some((p,i)=>i && p.equals(points[i-1]))) throw Error('Repeated tube point');
    const curve=points.length===2 ? new THREE.LineCurve3(...points) : new THREE.CatmullRomCurve3(points);
    return new THREE.TubeGeometry(curve,points.length===2?1:96,spec.radius,16);
  }
  if (spec.shape==='ring') {
    if (!positive(spec.radius) || !positive(spec.thickness) || spec.thickness>=spec.radius)
      throw Error('A ring needs a major radius and smaller tube radius');
    return new THREE.TorusGeometry(spec.radius,spec.thickness,12,128);
  }
  const [x,y,z] = triple(spec.size, spec.name).toArray();
  if (Math.min(x,y,z) <= 0) throw new Error('Positive dimensions required for '+spec.name);
  if (spec.shape === 'ellipsoid') return new THREE.SphereGeometry(1,64,32).scale(x/2,y/2,z/2);
  if (spec.shape === 'cylinder') return new THREE.CylinderGeometry(x, z, y, 48);
  if (spec.shape !== 'box') throw new Error('Unsupported solid '+spec.shape);
  const r = spec.bevel ?? 0;
  if (!Number.isFinite(r) || r < 0 || 2*r > Math.min(x,y,z)) throw new Error('Invalid bevel');
  return r ? new RoundedBoxGeometry(x,y,z,3,r) : new THREE.BoxGeometry(x,y,z);
}

function track(node, keys, frames) {
  if (!Array.isArray(keys) || keys[0]?.frame !== 0) throw new Error('Begin motion at frame zero');
  const poses = keys.map((key,i) => {
    if (!Number.isInteger(key.frame) || key.frame >= frames || (i && key.frame <= keys[i-1].frame))
      throw new Error('Unordered or out-of-range set motion');
    return {
      frame:key.frame,
      offset:triple(key.offset ?? [0,0,0], node.name),
      turn:triple(key.turn ?? [0,0,0], node.name),
      linear:key.linear
    };
  });
  const base = node.position.clone();
  const rotation = new THREE.Vector3(node.rotation.x, node.rotation.y, node.rotation.z);
  return frame => {
    const next = poses.findIndex(k => k.frame >= frame);
    const i = next < 0 ? poses.length-1 : next;
    const a = poses[Math.max(0,i-1)], b = poses[i];
    const t = a === b ? 1 : THREE.MathUtils.clamp((frame-a.frame)/(b.frame-a.frame),0,1);
    const u = a.linear ? t : t*t*(3-2*t);
    node.position.lerpVectors(a.offset,b.offset,u).add(base);
    const angles = new THREE.Vector3().lerpVectors(a.turn,b.turn,u).add(rotation);
    node.rotation.setFromVector3(angles);
  };
}

export function buildSet(plan, frames) {
  if (!Number.isInteger(frames) || frames < 1) throw new Error('Invalid set duration');
  const textures = plan.textures ?? {};
  if (typeof textures !== 'object' || Array.isArray(textures) ||
      !Object.values(textures).every(x => typeof x === 'string' && x))
    throw new Error('Use a mesh to texture layer map');
  const clips = plan.clips ?? [];
  if (!Array.isArray(clips) || clips.some(x => typeof x !== 'string' || !x.trim()) ||
      new Set(clips).size !== clips.length) throw new Error('Invalid animation clip names');
  if (plan.file !== undefined) {
    if (typeof plan.file !== 'string' || !plan.file.endsWith('.glb') || plan.objects !== undefined)
      throw new Error('Choose one GLB or an object list');
    return null;
  }
  if (!Array.isArray(plan.objects) || !plan.objects.length || clips.length)
    throw new Error('Provide named solids or a GLB for animation clips');
  const scene = new THREE.Group();
  const nodes = new Map(), materials = new Map(), updates = [];
  for (const [name, spec] of Object.entries(plan.materials ?? {})) {
    if (!/^#[a-f0-9]{6}$/i.test(spec.color) ||
        ![spec.roughness ?? 0.75, spec.metalness ?? 0].every(x => Number.isFinite(x) && x>=0 && x<=1))
      throw new Error('Invalid material '+name);
    materials.set(name, new THREE.MeshStandardMaterial({
      color:spec.color, roughness:spec.roughness ?? 0.75, metalness:spec.metalness ?? 0
    }));
  }
  let meshes = 0;
  for (const spec of plan.objects) {
    if (typeof spec.name !== 'string' || !spec.name.trim() || nodes.has(spec.name))
      throw new Error('Missing or duplicate object name');
    const parent = spec.parent === undefined ? scene : nodes.get(spec.parent);
    if (!parent) throw new Error('Define parent first for '+spec.name);
    let node;
    if (spec.shape === 'group') node = new THREE.Group();
    else {
      if (!materials.has(spec.material)) throw new Error('Missing material on '+spec.name);
      node = new THREE.Mesh(solid(spec), materials.get(spec.material));
      const finish=plan.materials[spec.material].finish;
      if(finish!==undefined){
        const finishes = new Map([['black',0],['gold',1],['silver',2],['dish',3],['iron',4],
          ['foil',5],['lens',6],['copper',7],['ivory',8],['wood',10],['chrome',11],
          ['brass',12],['lacquer',13],['vinyl',15],['lamp',17]]);
        if(plan.renderer!=='cinema'||!finishes.has(finish)) throw Error('Use a supported cinema finish');
        node.userData.mat=finishes.get(finish);
      }
      meshes++;
    }
    node.name = spec.name;
    node.position.copy(triple(spec.position, node.name));
    node.rotation.setFromVector3(triple(spec.rotation ?? [0,0,0], node.name));
    parent.add(node);
    nodes.set(node.name, node);
    if (spec.keys !== undefined) updates.push(track(node,spec.keys,frames));
  }
  if (!meshes) throw new Error('Empty 3D set');
  for (const name of Object.keys(textures)) {
    if (!nodes.get(name)?.isMesh) throw new Error('Unknown mesh '+name);
  }
  return {scene, animations:[], apply:frame => updates.forEach(update => update(frame))};
}
