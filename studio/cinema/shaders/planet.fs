#version 330
in vec2 pos;
out vec4 result;
uniform sampler2D rings,clouds,stars;
uniform vec3 pl, sun;
uniform vec2 orient;
uniform float phase,clock,starspin,flare;
uniform vec2 sunxy;
uniform float screenHeight;
float sat(float f){return clamp(f,0.,1.);}
const float pi=3.14159265;
float band(float r){
 if(r<1.1||r>2.4)return 0.;
 return textureLod(rings,vec2((r-1.)/1.4,.5),0.).r;
}
float trace(vec3 o,vec3 d,vec3 axis){
 vec3 so=o+.109*dot(o,axis)*axis, sd=d+.109*dot(d,axis)*axis;
 float b=dot(so,sd),a=dot(sd,sd),c=dot(so,so)-1.;
 float h=b*b-a*c;
 if(h<=0.)return 1e4;
 float hit=(-b-sqrt(h))/a;
 return (hit>.0001)?hit:1e4;
}
void main(){
 vec2 q=pos*vec2(1.77777778,1);
 float D=6.2, focal=pl.z*D;
 vec3 o=vec3(-pl.xy/pl.z,D);
 vec3 d=normalize(vec3(q/focal,-1.));
 vec3 n=vec3(-sin(orient.x)*cos(orient.y),cos(orient.x)*cos(orient.y),sin(orient.y));
 vec3 ex=normalize(cross(n,vec3(0.,0.,1.))),ez=cross(ex,n);
 float hit=trace(o,d,n);
 vec3 base=vec3(.012,.021,.037);
 float dust=texture(stars,(q+vec2(starspin,clock*.005))*.39).r;
 vec3 col=base+dust*vec3(.72,.81,.99);
 vec3 c=vec3(o+.109*dot(o,n)*n);
 vec3 dn=normalize(d+.109*dot(d,n)*n);
 float rad=length(cross(dn,c));
 float glow=max(0.,1.-.8*length(q-sunxy));
 vec3 light=normalize(sun);
 float air=pow(sat(dot(normalize(o-d*dot(o,d)),light)+.06),1.6);
 if(hit<999.){
  vec3 p=o+d*hit;
  vec3 norm=normalize(p+.231*dot(p,n)*n);
  float L=dot(norm,light);
  float nv=sat(-dot(norm,d));
  vec2 uv=vec2(atan(dot(p,ez),dot(p,ex))/(2.*pi)+.5+phase,.5+asin(clamp(1.1085*dot(p,n),-1.,1.))/pi);
  vec3 cloud=textureLod(clouds,uv,0.).rgb;
  float sr=-dot(p,n)/dot(light,n);
  float shade=1.;
  if(sr>0.){float rr=length(p+light*sr); shade=1.-.83*smoothstep(.05,.77,.5*band(rr)+.25*band(rr-.002)+.25*band(rr+.002));}
  col=(cloud*vec3(1.05,1,.96))*pow(sat((L+.085)*.99),.65)*(.86+.18*nv)*shade;
  col+=vec3(.025,.039,.055)*(.72+.7*nv)*cloud;
  col+=vec3(.45,.74,1.)*pow(1.-nv,3.)*(.065+.43*max(0.,L));
  col+=vec3(.42,.69,.91)*pow(1.-nv,9.)*air*.6;
 } else {
  float dd=max(0.,rad-1.);
  col+=vec3(.53,.74,1.)*(.035+air*.72)*(.59*exp(-dd*115.)+.15*exp(-dd*19.));
 }
 float rt=-dot(o,n)/dot(d,n);
 if(rt>0.&&rt<hit){
  vec3 p=o+d*rt;
  float r=length(p);
  if(r<2.4&&r>1.08){
   float u=(r-1.)/1.4;
   float width=max(1./8192.,.78/(screenHeight*pl.z*abs(dot(n,d))));
   float m=max(0.,log2(width*8192.));
   float density=textureLod(rings,vec2(u,.5),m).r;
   float a=min(1.,density*1.9);
   float shad=trace(p,light,n)<999.?0.06:1.;
   float k=dot(light,n)*dot(o,n);
   vec3 ring=mix(vec3(.44,.373,.315),vec3(.96,.856,.71),density);
   if(r>2.026)ring*=vec3(.83,.9,.99);
   ring*=shad*(.82+.15*dot(-normalize(p),light))*(k<0.?.52:1.);
   col=mix(col,ring,a);
  }
 }
 float dist=length(q-sunxy);
 col+=flare*vec3(1.,.746,.452)*(.013/(.02+dist)+.21*glow*glow+1.5*exp(-dist*25.)+.33*exp(-abs(q.y-sunxy.y)*185.-dist*2.2));
 result=vec4(col,1.);
}
