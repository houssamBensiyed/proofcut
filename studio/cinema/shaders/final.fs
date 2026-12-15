#version 330
uniform sampler2D img;
uniform float clock, flash;
in vec2 pos;
out vec4 result;
void main(){
 vec2 uv=pos*.5+.5;
 vec3 c=textureLod(img,uv,0.).rgb;
 vec3 b=textureLod(img,uv,3.).rgb;
 vec3 b2=textureLod(img,uv,5.).rgb;
 c+=.21*max(vec3(0.),b-.6)+.14*max(vec3(0.),b2-.37);
 c+=.015*vec3(1.,.75,.55);
 c*=1.-.19*dot(pos,pos)*.72;
 c=mix(c,vec3(1.,.961,.862),flash);
 float noise=fract(52.982*fract(dot(gl_FragCoord.xy+clock*12.,vec2(.06711056,.00583715))));
 c+=.023*(noise-.5);
 result=vec4(c,1.);
}
