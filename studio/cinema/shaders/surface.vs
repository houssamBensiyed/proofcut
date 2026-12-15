#version 330
uniform mat4 mvp,world;
in vec3 p,nm,rgb;
in vec2 tc,material;
in float mat;
out vec3 n,wp,lp,color;
out vec2 uv,finish;
flat out int id;
void main(){
 vec4 pos=world*vec4(p,1.);
 gl_Position=mvp*pos;
 wp=pos.xyz;lp=p;n=mat3(world)*nm;uv=tc;id=int(mat+.1);
 color=rgb;finish=material;
}
