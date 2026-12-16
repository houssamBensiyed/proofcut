import * as T from 'three';
import {assembly} from './parts.mjs';

// Model in centimetres. The stylus lands at r=12.4, inside the lead-in.
export function turntable({rpm=100/3, frameOffset=0}) {
  const scene=new T.Group(), platter=new T.Group();
  scene.add(platter);platter.userData.moving=true;
  const {box,cy,rod,ring}=assembly(scene), disk=assembly(platter);
  const black=0, chrome=11, gun=4, steel=2, brass=12, red=13, ivory=8;
  const pi=Math.PI,tau=2*pi;
  box([2,-3,0],[43,3.6,35],10,undefined,.55);
  box([2,-1.26,0],[42.94,.22,34.94],gun,undefined,.09);
  box([2,-1.12,0],[42.68,.17,34.68],0,undefined,.07);
  for(const x of [-16,20]) for(const z of [-14,14]) {
    cy([x,-5.45,z],2,1.5,black);cy([x,-5.26,z],2.03,.21,steel);
  }
  box([0,-6.35,0],[250,.3,250],14);
  disk.cy([0,-.48,0],15.45,1.02,chrome,196);
  for(let j=0;j<6;j++) disk.ring(15.46,-.85+j*.14,.034,gun,192);
  disk.cy([0,.15,0],15.29,.26,black,192);
  disk.cy([0,.365,0],15.02,.17,15,224);
  disk.cy([0,.458,0],4.89,.02,16,160);
  disk.cy([0,.775,0],.36,.72,chrome,40,.37);
  disk.ring(.351,1.126,.019,steel);
  for(let j=0;j<3;j++) disk.ring(4.47+.094*j,.47,.015,ivory,128);
  // Knurled speed dial, cue button and pilot lamp.
  for(const [x,z] of [[-16,14],[-16,-14],[20,14]]){
    cy([x,-.76,z],1.25,.56,black,64);
    cy([x,-.46,z],1.18,.18,chrome,64);
    cy([x,-.34,z],1.05,.09,gun,64);
    box([x,-.29,z+.67],[.055,.023,.68],ivory);
    for(let i=0;i<36;i++)cy([x+1.23*Math.cos(tau*i/36),-.66,z+1.23*Math.sin(tau*i/36)],.032,.32,steel,5);
  }
  cy([-13.6,-.96,14],.25,.18,chrome);
  cy([-13.6,-.84,14],.19,.15,17);
  // Bearings, graduated pivot and counterweight.
  const p=[18,3.15,-9], q=[8.8,2.44,8.74];
  for(const [y,r,h,m] of [[-.6,3.6,.94,gun],[.02,3.22,.52,chrome],[.65,2.58,.86,black],[1.42,2.43,.66,chrome],[2.18,1.84,1,gun],[3.1,1.66,1.62,black],[4.04,1.86,.32,steel],[4.35,1.48,.38,gun],[4.61,.55,.15,chrome]])
    cy([18,y,-9],r,h,m,64);
  for(let j=0;j<60;j++){
    const a=tau*j/60;
    box([18+2.51*Math.sin(a),1.76,-9+2.51*Math.cos(a)],[.04,.04,j%5?.22:.58],black,[0,a,0]);
  }
  rod(p,[20.68,3.36,-14.3],.45,chrome,28);
  rod([19.24,3.25,-11.44],[20.53,3.35,-14],1.72,black,64);
  for(let j=0;j<10;j++) rod([19.3+j*.12,3.25,-11.56-j*.238],[19.34+j*.12,3.25,-11.64-j*.238],1.74,chrome,56);
  rod(p,[13,2.81,2],.51,chrome,40);
  rod([13.27,2.83,1.45],q,.51,chrome,40);
  rod([13.43,2.84,1.1],[12.54,2.76,2.76],.565,gun,40);
  rod([9.97,2.53,6.84],q,.62,black,40);
  for(let j=0;j<4;j++)rod([9.81-.14*j,2.52,7.1+.23*j],[9.77-.14*j,2.52,7.17+.23*j],.642,chrome,40);
  // Cartridge and cantilever. The diamond tip meets the groove plane at y=.45.
  const head=new T.Group(); head.position.set(8.8,0,8.74); head.rotation.y=-.18;scene.add(head);
  const h=assembly(head);
  h.box([0,2.43,-.32],[2.27,.4,3.79],gun,undefined,.14);
  h.box([0,1.91,.24],[1.82,.69,2.48],black,undefined,.13);
  h.box([0,1.34,.35],[1.62,.6,2.08],red,undefined,.095);
  h.box([0,1.27,1.39],[.81,.061,.035],ivory);
  h.box([0,1.18,.68],[.68,.48,1.14],black,undefined,.07);
  for(const x of [-.67,.67]){
    h.cy([x,2.69,.55],.2,.17,chrome,32);
    h.box([x,2.786,.55],[.32,.016,.043],black,[0,x,0]);
    for(let i=0;i<7;i++)h.box([x*1.36,1.9,-.64+i*.24],[.058,.45,.07],steel);
  }
  h.rod([.94,2.42,-.25],[3.23,3.07,.11],.12,steel,16);
  h.rod([3.18,3.07,.11],[4.37,3.15,.27],.17,black,18);
  h.rod([0,1.02,-.06],[0,.68,1.34],.075,brass,16,.051);
  h.cy([0,.58,1.31],.075,.26,8,10,.007);
  return {scene,apply(frame){platter.rotation.y=-(frame+frameOffset)/24*tau*rpm/60;}};
}
