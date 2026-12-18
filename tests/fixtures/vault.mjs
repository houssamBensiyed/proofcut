// Offline, fictional test scene. The route and projected labels use the same floor coordinates.
import {createRequire} from 'node:module';
import {readFile, writeFile} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {resolve, dirname} from 'node:path';
// Run the actual project-local source copy with dependencies from the checkout.
const require=createRequire(resolve('package.json'));
const {chromium}=require('playwright-core');
import assert from 'node:assert/strict';

const [setFile, shot, output] = process.argv.slice(2);
const settings = JSON.parse(await readFile(setFile, 'utf8'));
const modules=dirname(require.resolve('three'));
const browser = await chromium.launch({
  executablePath:process.env.CHROMIUM_PATH || '/usr/bin/chromium',
  args:['--enable-unsafe-swiftshader'], headless:true,
});
try {
  const page = await browser.newPage();
  await page.route('**/*', async route => {
    const {origin, pathname} = new URL(route.request().url());
    if (origin !== 'http://fixture.local') return route.abort();
    if (pathname === '/') return route.fulfill({contentType:'text/html',body:'<!doctype html>'});
    if (['/three.module.js','/three.core.js'].includes(pathname))
      return route.fulfill({path: resolve(modules,pathname.slice(1)),
        contentType:'text/javascript'});
    return route.abort();
  });
  await page.goto('http://fixture.local');
  await page.evaluate(async ({settings,shot}) => {
    const T = await import('/three.module.js');
    const canvas = document.createElement('canvas');
    canvas.width=1920; canvas.height=1080;
    const ctx=canvas.getContext('2d');
    const gold=settings.accent, cream='#f6eddb', dark='#101c23';
    const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
    renderer.setSize(1536,864);
    renderer.shadowMap.enabled=true;
    renderer.shadowMap.type=T.PCFShadowMap;
    const scene=new T.Scene(), camera=new T.OrthographicCamera(-6,6,3.375,-3.375,0.1,60);
    const map=shot==='plan';
    const box=new T.BoxGeometry(), mats=new Map();
    function block(size, pos, color, parent=scene) {
      if (!mats.has(color)) mats.set(color, new T.MeshStandardMaterial({color,roughness:0.8}));
      const m=new T.Mesh(box,mats.get(color));
      m.scale.set(...size); m.position.set(...pos); parent.add(m);
      m.castShadow=true; m.receiveShadow=true;
      return m;
    }
    const key=new T.DirectionalLight('#fff0d9',settings.key);
    key.position.set(3,8,4); key.castShadow=true; key.shadow.mapSize.set(1024,1024);
    Object.assign(key.shadow.camera,{left:-6,right:6,bottom:-5,top:5});
    key.shadow.normalBias=0.012;
    scene.add(key,new T.HemisphereLight('#d4edff','#505969',1.12));
    block([9,0.32,4.5],[0,-0.2,0],'#22343f');
    for(let i=0;i<12;i++) for(let j=0;j<6;j++)
      block([0.735,0.05,0.735],[0.75*(i-5.5),-0.025,0.75*(j-2.5)],
        (i+j)%3===0?'#637987':'#6b818d');
    block([9,1.85,0.18],[0,0.9,-2.2],'#354a57');
    for(const x of [-4.4,4.4]) block([0.16,0.46,4.5],[x,0.21,0],'#516974');
    const door=settings.door;
    for(const sign of [-1,1]) {
      const height=sign===1 ? 0.40 : 2.15;
      block([0.35,height,1.36],[door,height/2,sign*1.58],'#354a57');
      block([0.49,height+0.04,0.12],[door,height/2,sign*0.9],'#9fb4bd');
    }
    // Open door, hinged at the rear jamb. The cart clears the door by 0.55 m.
    block([1.8,2.1,0.22],[door+0.9,1.05,-0.9],'#202e37');
    block([1.58,1.92,0.04],[door+0.9,1.05,-0.77],'#617481');
    for(const x of [0.16,1.64]) for(const y of [0.22,1.84])
      block([0.1,0.10,0.12],[door+x,y,-0.70],'#bac9cc');
    const wheel=new T.Mesh(new T.TorusGeometry(0.44,0.043,8,32),mats.get('#202e37'));
    wheel.position.set(door+0.9,1.1,-0.65); scene.add(wheel);
    for(let i=0;i<4;i++) block([0.87,0.055,0.07],[door+0.9,1.1,-0.64],'#202e37').rotation.z=i*Math.PI/4;
    block([0.2,0.2,0.18],[door+0.9,1.1,-0.58],gold);
    for(let i=0;i<10;i++) {
      const x=-4.06+i*0.9;
      block([0.82,1.32,0.38],[x,0.7,-1.89],'#2c3c47');
      for(let j=0;j<4;j++) {
        block([0.77,0.29,0.12],[x,0.22+0.32*j,-1.67],'#536871');
        block([0.24,0.05,0.05],[x,0.24+0.32*j,-1.60],'#9fb4bd');
      }
    }
    for(const z of [-0.46,0.46]) block([8.25,0.018,0.045],[0,0.012,z],'#e6dec9');
    block([0.095,0.03,1.40],[settings.end,0.015,0],gold);
    const cart=new T.Group(); scene.add(cart);
    block([0.72,0.12,0.55],[0,0.22,0],'#122530',cart);
    block([0.66,0.54,0.48],[0,0.54,0],gold,cart);
    for(const x of [-0.21,0.21]){
      block([0.04,0.55,0.49],[x,0.54,0],'#372f2e',cart);
      for(const z of [-0.21,0.21]){
        const tire=new T.Mesh(new T.CylinderGeometry(0.105,0.105,0.10,20),mats.get('#122530'));
        tire.position.set(x,0.11,z); tire.rotation.x=Math.PI/2; cart.add(tire);
      }
    }
    block([0.18,0.13,0.02],[0,0.54,0.244],cream,cart);
    const text=(s,x,y,h,c=cream,face='monospace')=>{
      ctx.font='bold '+h+'px '+face;ctx.fillStyle=c;ctx.fillText(s,x,y);
    };
    const rule=(x,y,w,h,c)=>{ctx.fillStyle=c;ctx.fillRect(x,y,w,h)};
    function project(x,y,z){
      const v=new T.Vector3(x,y,z).project(camera);
      return [(1+v.x)*960,(1-v.y)*540];
    }
    function callout(x,y,z,label){
      const [a,b]=project(x,y,z);
      const stop=label==='STOP';
      const left=stop?a-268:a+54, baseline=stop?b+65:b-74;
      ctx.strokeStyle=cream;ctx.lineWidth=3;
      ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(stop?left+205:left,baseline);ctx.lineTo(stop?left:left+205,baseline);ctx.stroke();
      ctx.fillStyle=gold;ctx.beginPath();ctx.arc(a,b,8,0,2*Math.PI);ctx.fill();
      rule(left,baseline-54,205,52,dark);text(label,left+20,baseline-16,32);
    }
    window.draw = frame => {
      const u=Math.min(frame/39,1), t=u*u*(3-2*u);
      const bg=ctx.createRadialGradient(920,540,120,900,560,1040);
      bg.addColorStop(0,'#344957');bg.addColorStop(1,'#0c151b');
      ctx.fillStyle=bg;ctx.fillRect(0,0,1920,1080);
      if(shot==='document'){
        rule(0,0,1920,1080,'#ebe3d0');
        text('TRANSFER REGISTER',208,249,92,dark,'sans-serif');
        text('FICTIONAL RECORD     /    TEST 07',215,324,34,'#584f43');
        rule(210,381,1490,7,dark);
        for(const [x,label,value] of [[215,'TIME','09.14'],[722,'GATE','07'],[1170,'DIRECTION','EAST']]){
          text(label,x,490,40,dark);text(value,x,666,132,dark);
        }
        rule(210,750,1490,3,dark);text('ARCHIVE     /     TRANSPORT LOG',215,858,36,dark);
      } else {
        camera.position.set(map?0:3.6-1.2*t,map?14:8,map?0.001:11);
        camera.lookAt(0,0.36,0);
        camera.zoom=map?1.06+0.06*t:0.99+0.025*t;
        camera.updateProjectionMatrix();
        cart.position.x=shot==='room'? -3.2+t*2.5:map?-0.7+2.1*t:1.4+(settings.end-1.4)*t;
        renderer.render(scene,camera);
        ctx.drawImage(renderer.domElement,0,0,1920,1080);
        if(map) {
          const [x,y]=project(-3.2,0.05,0.25), [end]=project(cart.position.x,0.05,0.25);
          rule(x,y-5,end-x,10,gold);
          callout(door,0.1,-0.9,'GATE 07');
          rule(1240,715,248,68,dark);text('EAST  →',1270,764,44);
        } else if(shot==='room') callout(door+0.9,1.1,-0.55,'GATE 07');
        else callout(settings.end,0.03,0.55,'STOP');
        text('FICTIONAL RECONSTRUCTION',165,124,30);
        text(map?'FLOOR PLAN':'EAST VAULT',1490,124,32,gold);
      }
      return canvas.toDataURL('image/png').split(',')[1];
    };
  },{settings,shot});
  const draw = i => page.evaluate(n=>window.draw(n),i);
  if (shot==='document') await writeFile(output, Buffer.from(await draw(0),'base64'));
  else {
    const encoder=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','24',
      '-c:v','png','-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','3',
      '-crf','16','-pix_fmt','yuv420p',output],{stdio:['pipe','ignore','inherit']});
    const closed=once(encoder,'close');
    const sought=await draw(24);
    for(let i=0;i<48;i++) {
      const value=await draw(i);
      if(i===24) assert.ok(value===sought,'direct seek drift');
      if(!encoder.stdin.write(Buffer.from(value,'base64'))) await once(encoder.stdin,'drain');
    }
    encoder.stdin.end();
    assert.equal((await closed)[0],0);
  }
} finally { await browser.close(); }
