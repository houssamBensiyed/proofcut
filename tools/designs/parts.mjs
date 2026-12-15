import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export function assembly(group) {
const v=(...a)=>new T.Vector3(...a),pi=Math.PI,tau=2*pi;
function add(g,m,p=[0,0,0],rot=[0,0,0]) {
 const obj=new T.Mesh(g);obj.userData.mat=m;obj.position.set(...p);obj.rotation.set(...rot);group.add(obj);return obj;
}
const box=(p,s,m,rot,b=0)=>add(b?new RoundedBoxGeometry(...s,1,b):new T.BoxGeometry(...s),m,p,rot);
const cy=(p,r,h,m,n=32,r2=r,rot)=>add(new T.CylinderGeometry(r,r2,h,n),m,p,rot);
function rod(a,b,r,m,n=8,r2=r){
 const va=v(...a),vb=v(...b),d=vb.clone().sub(va),o=cy(va.clone().lerp(vb,.5).toArray(),r,d.length(),m,n,r2);
 o.quaternion.setFromUnitVectors(v(0,1,0),d.normalize());return o;
}
function polar(r,a,y){return [r*Math.sin(a),y,r*Math.cos(a)]}
function ring(r,y,t,m,n=96){return add(new T.TorusGeometry(r,t,6,n),m,[0,y,0],[pi/2,0,0])}
return {add,box,cy,rod,polar,ring};
}
