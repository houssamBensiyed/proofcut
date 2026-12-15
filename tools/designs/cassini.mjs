import * as T from 'three';
import {assembly} from './parts.mjs';
export function cassini(){
const scene=new T.Group(), {add,box,cy,rod,polar,ring}=assembly(scene),pi=Math.PI,tau=2*pi;
const black=0,gold=1,silver=2,dish=3,iron=4,foil=5,lens=6,copper=7,white=8;
cy([0,-.28,0],.889,3.47,foil,12)
for(let y of [-1.99,-1.92,-1.14,-.01, .62,.72,1.43,1.49]) cy([0,y,0],.94,.052,silver,12);
for(let i=0;i<12;i++){
 const a=tau*(i+.5)/12
 box(polar(.883,a,1.075), [.44,.61,.12],i%2?gold:foil,[0,a,0],.025);
 box(polar(.886,a,-.44), [.44,1.73,.09],i%4?foil:iron,[0,a,0],.012);
 box(polar(.888,a,-1.627), [.44,.59,.12],i%3?gold:foil,[0,a,0]);
 for(let h=0;h<3;h++) box(polar(.953,a,.88+h*.154),[.345,.008,.009],iron,[0,a,0]);
 rod(polar(.919,a-.26,-1.93),polar(.919,a-.26,1.48),.013,silver);
 if(i%3===2)for(let j=0;j<10;j++)box(polar(.948,a,-1.14+j*.148),[.39,.044,.04],iron,[.5,a,0])
}
for(let s of [-1,1]){
 cy([.97*s,-.41,0],.36,1.52,gold,16)
 cy([.97*s,.40,0],.20,.18,gold,16,.36)
 cy([.97*s,-1.21,0],.36,.16,gold,16,.19)
 for(let y of [-1,-.29,.27])cy([.97*s,y,0],.373,.07,iron,16);
}
// 4 m high gain reflector, sandwich back, radial stiffeners and quadripod.
for(let k=0;k<2;k++){
 let curve=[]; for(let i=0;i<=32;i++){const x=2*i/32;curve.push(new T.Vector2(x,1.88+.118*x*x-k*.066))}
 add(new T.LatheGeometry(curve,100),k?iron:dish);
}
ring(2,2.318,.042,silver);ring(1.97,2.35,.012,white);
for(let i=0;i<36;i++){
 let a=tau*i/36;
 for(let j=0;j<4;j++){
 let r=.42+j*.39,b=r+.39;
 rod(polar(r,a,1.792+.118*r*r),polar(b,a,1.792+.118*b*b),.021,black,5);
 }
 if(i%3===0) rod(polar(.77,a,1.49),polar(1.30,a,1.97),.039,silver)
 if(i%9===0){
 let q=polar(.18,a,2.995);
 for(let delta of [-.065,.065])rod(polar(1.78,a+delta,2.25),q,.02,iron);
 }
}
cy([0,1.68,0],.56,.38,foil,16,.76);cy([0,2,0],.105,.24,iron);
cy([0,2.91,0],.274,.13,iron,40,.19);cy([0,3.003,0],.265,.067,dish,40,.27);
cy([0,3.114,0],.07,.19,silver);cy([0,3.22,0],.09,.10,black);
// Imaging science platform
box([0,.363,1.056],[1.28,.81,.45],gold,[0,0,0],.035);
for(let [i,x,y,r] of [[0,-.38,.53,.203],[1,.09,.548,.125],[2,.423,.535,.101],[3,-.03,.158,.173],[4,.393,.18,.11]]){
 let l=i===0?2.05:1.76
 rod([x,y,1],[x,y,l],r,black,20);
 for(let z=1.36;z<l;z+=.16)rod([x,y,z],[x,y,z+.034],r*1.035,iron,20)
 rod([x,y,l],[x,y,l+.013],r*.88,silver,24);
 rod([x,y,l],[x,y,l+.016],r*.735,lens,24)
}
for(let side of [-1,1]){
 box([side*.925,.41,.8],[.5,.45,.47],iron,[0,0,0],.025);
 box([side*.925,.665,.8],[.53,.085,.58],silver)
 for(let j=0;j<7;j++)box([side*.925,.27+.047*j,1.05],[.46,.017,.032],black)
}
// Three finned radioisotope generators.
for(let i=0;i<3;i++){
 let a=tau*i/3+.12;
 const p=(r,y,k=0)=>polar(r,a+k,y);
 rod(p(.86,-1.43),p(1.23,-1.43),.177,silver);
 rod(p(1.18,-1.43),p(2.29,-1.43),.154,black,16)
 for(let j=0;j<9;j++) rod(p(1.18+j*.126,-1.43),p(1.2+j*.126,-1.43),.164,iron,16);
 for(let j=0;j<8;j++){
 let b=j*pi/4;
 let q=p(1.735,-1.43),o=box(q,[.014,.135,1.08],iron,[0,0,0]);
 o.quaternion.setFromEuler(new T.Euler(0,a,b,'YXZ'));o.translateY(.206)
 }
 for(let j of [-.32,.32])rod(p(.92,-1.93,j),p(1.23,-1.52),.02,silver)
 rod(p(.98,-1.87),p(4.2,-3.82),.012,white);
}
cy([0,-2.112,0],.87,.162,black,24);ring(.75,-2.21,.032,gold)
for(let x of [-.25,.25]){
 cy([x,-2.346,0],.085,.39,iron,24,.21);
 cy([x,-2.545,0],.187,.01,black,24);
}
// Folding magnetometer boom
let anchor=(x,k)=>[x,.89+Math.sin(k*tau/3)*.091,-.37+Math.cos(k*tau/3)*.091]
for(let j=0;j<3;j++){
 rod(anchor(.8,j),anchor(10.84,j),.012,silver,6);
 for(let i=0;i<32;i++){
  let x=.91+i*.31;
  rod(anchor(x,j),anchor(x+.31,j+(i%2?1:-1)),.006,iron,5);
 }
}
for(let x of [1.06,2.9,5.76,10.84])box([x,.89,-.37],[.22,.235,.21],gold);
rod([-.5,.73,-.4],[-3.95,.73,-.4],.04,iron);
box([-3.99,.73,-.4],[.45,.43,.47],silver);
for(let i=0;i<14;i++){
 let a=tau*i/14;
 rod(polar(.68,a,-.85),polar(1.098,a+.32,.495),.016,copper)
}
return {scene, apply(){}};
}
