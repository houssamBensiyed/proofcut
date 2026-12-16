#version 330
uniform vec3 lamp,eye;
uniform sampler2D foil,labelImage;
uniform bool hasLabel;
uniform sampler2DShadow shadow;
uniform mat4 lm;
in vec2 uv;
uniform float bias,exposure;
uniform vec3 keyColor,fill;
in vec3 n,wp,lp,color;
in vec2 finish;
flat in int id;
out vec4 result;
const vec3 base[9]=vec3[9](vec3(.085,.09,.105),vec3(.91,.563,.177),vec3(.56,.565,.595),vec3(.92,.906,.843),vec3(.226,.235,.27),vec3(.12,.12,.128),vec3(.036,.126,.198),vec3(.64,.275,.093),vec3(.84,.815,.696));
void main(){
 vec3 N=normalize(n);
 vec3 V=normalize(eye-wp);
 if(dot(N,V)<0.)N=-N;
 vec3 L=lamp;
 float shine=id==0?.12:1.;
 float glint=.5;
 vec3 albedo=base[min(id,8)];
 float rough=.5;
 if(id==9){albedo=color;rough=finish.x;shine=mix(.13,1.,finish.y);}
 if(id==10){
   float grain=texture(foil,lp.xz*vec2(.03,.32)+lp.y*.27).r;
   albedo=vec3(.44,.201,.088)*(.54+.74*grain+.08*sin(49.*lp.y+6.*grain));
   shine=.26;
 }
 if(id==11||id==12){
   albedo=id==11?vec3(.53,.6,.68):vec3(.89,.55,.25);
   rough=.16;shine=1.25;glint=1.;
 }
 if(id==13){albedo=vec3(.98,.195,.062);shine=.31;}
 if(id==14){albedo=vec3(.052,.065,.082);shine=.018;}
 float r=length(lp.xz);
 float angle=atan(lp.z,lp.x);
 if(id==15){albedo=vec3(.046,.052,.065);shine=.05;glint=.1;}
 if(id==16){
   float a=angle+3.14;
   albedo=vec3(.96,.235,.073);
   vec3 paper=vec3(.97,.838,.616);
   vec3 ink=vec3(.075,.063,.084);
   if (lp.z<-.7 && r<4.38) albedo=paper;
   if (r<4.33 && lp.z<-.7 && mod(lp.x+.5*lp.z, .35)<.15) albedo=ink;
   if(r<2.15 || abs(r-4.17)<.026)albedo=ink;
   if(abs(r-1.99)<.045 || abs(r-.73)<.035)albedo=paper;
   if(length(lp.xz-vec2(0,3.1))<.69)albedo=paper;
   if(length(lp.xz-vec2(.58,3.1))<.69)albedo=ink;
   albedo*=.89+texture(foil,lp.xz*.26).r*.18;
   if(hasLabel) albedo=texture(labelImage,lp.xz/9.78+0.5).rgb;
   shine=.02;glint=.1;
 }
 if(id==17){result=vec4(1.,.36,.065,1.);return;}

 if(id==1||id==5){
  vec2 a=uv*1.31;
  vec3 r=vec3(texture(foil,a).r,texture(foil,a+vec2(.11,.31)).r,texture(foil,a+vec2(.6,.81)).r);
  N=normalize(N+(r-.5)*1.23);
  albedo*=.62+.65*r.x;
  shine=1.3;glint=.98;
 }else if(id==3){
  vec2 a=(wp.xz);
  float az=atan(a.x,a.y);
  float t=abs(fract(az*36./6.2831853)-.5);
  albedo*=.94+.05*sin(floor(az*36./6.2831853)*31.141)+.03*texture(foil,a*2.).r;
  albedo*=1.-.26*smoothstep(.48,.50,t);
  shine=.12;glint=.1;
 }
 float ndl=max(0.,dot(N,L)),nv=max(0.,dot(N,V));
 vec3 Q=(lm*vec4(wp+bias*N,1.)).xyz*.5+.5;
 float sh=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
   sh+=texture(shadow,vec3(Q.xy+vec2(i,j)*.00052,Q.z-.00065))/9.;

 if(any(greaterThan(abs(Q-.5),vec3(.5))))sh=1.;
 float sunlit=pow(ndl,.66)*sh;
 float spec=pow(max(dot(N,normalize(V+L)),0.),id==6?95.:mix(117.,7.,sqrt(rough)));
 vec3 tint=id==1?vec3(1.,.74,.33):vec3(1.);
 vec3 c=albedo*sunlit*keyColor+sh*spec*tint*shine;
 c+=albedo*fill*(.64+.46*N.y);
 c+=vec3(.83,.62,.42)*max(dot(N,normalize(vec3(1.,-.35,.54))),0.)*.327*albedo;
 c+=.27*pow(1.-nv,3.)*vec3(.73,.88,1.)*glint;
 c+=vec3(.011,.014,.019);
 vec3 refl=reflect(-V,N);
 if(id==11||id==12||id==2){
   // Long softbox and window reflections across machined edges.
   float strip=exp(-60.*pow(abs(refl.x-.3),2.))+.74*exp(-110.*pow(abs(refl.z+.6),2.));
   c=c*.56+albedo*(.17+strip*.81+.26*smoothstep(.28,.61,refl.y));
 }
 if(id==15 && N.y>.6){
   float rad=r+angle*.0019;
   float fine=sin(281.*rad)+.34*sin(rad*510.);
   float tone=.52+.33*sin(rad*17.)+.09*sin(rad*101.);
   float tracks=step(.11,fract((r-5.4)/1.78));
   float lines=mix(.58,1.,tracks)*(.71+.23*tone+.16*fine*clamp(1.-fwidth(r)*15.,0.,1.));
   vec2 tangent=vec2(-wp.z,wp.x)/max(.001,r);
   float beam=abs(dot(tangent,normalize(V.xz+L.xz)));
   float side=abs(dot(tangent,normalize(V.xz+vec2(.85,-.54))));
   vec3 sheen=vec3(.67,.83,1.)*(.44*exp(-beam*beam*17.)+.24*exp(-beam*beam*215.));
   sheen+=vec3(1.,.67,.39)*(.4*exp(-side*side*42.)+.23*exp(-side*side*187.));
   c=(.25+.75*sh)*(vec3(.052,.063,.084)+sheen*lines+lines*.045);
   c+=vec3(.095,.115,.135)*pow(1.-nv,3.);
 }
 result=vec4(c*exposure,1.);
}
