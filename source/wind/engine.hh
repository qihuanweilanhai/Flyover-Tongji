#include <embree4/rtcore.h>
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
#include <cstdio>
#include <omp.h>
#include <random>
using namespace std;
using B=unsigned char;
struct V {
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 float len()const{return sqrtf(dot(*this));}
 V unit()const{return *this*(1.f/max(.00001f,len()));}
 V cross(V s)const{return {y*s.z-z*s.y,z*s.x-x*s.z,x*s.y-y*s.x};}
};
struct Vertex {V p,rgb;float m,u,v;};struct Tri {Vertex a,b,c;};
struct Index {unsigned a,b,c;};
struct Cam {V p,r,u,d;float f;
 V proj(V a)const {V q=a-p; float z=q.dot(d);float m=f/max(.001f,z);return {1920+m*q.dot(r),1080-m*q.dot(u),z};}
};
struct Map {B* data;int w,h;int sample(float u,float v){return data[int((u-floorf(u))*w)+int((v-floorf(v))*h)*w];}};
static float mortar[512*512];
static inline float tile(float x,float y){
 const int n=512;
 x+=18000.f;y+=18000.f;int ix=x,iy=y;float a=x-ix,b=y-iy;
 int i=ix&511,j=(ix+1)&511,k=(iy&511)*512,l=((iy+1)&511)*512;
 return (mortar[k+i]*(1-a)+mortar[k+j]*a)*(1-b)+(mortar[l+i]*(1-a)+mortar[l+j]*a)*b;
}
static float sat(float x){return max(0.f,min(1.f,x));}
static float smooth(float t){t=sat(t);return t*t*(3-2*t);}
static int enc(float x){return max(16,min(235,int(x+.5f)));}
static float sq(float x){return x*x;}
static V *lights;static Cam *cams;
constexpr int W=3840,H=2160,U=W/2,F=W*H,TILE=60,NUM=H/TILE,G=4,WG=W/G,HG=H/G;
inline V ray(const Cam& c,float x,float y){return c.d+c.r*((x-W/2)/c.f)+c.u*((H/2-y)/c.f);}
inline V mix(V a,V b,float x){return a+(b-a)*x;}
struct Ink {float a,y,u,v;Ink operator+(Ink b)const{return {a+b.a,y+b.y,u+b.u,v+b.v};}Ink operator*(float s)const{return {a*s,y*s,u*s,v*s};}};
static Ink ink[F];
static inline Ink tap(float x,float y){
 x=clamp(x,.0f,W-1.001f);y=clamp(y,.0f,H-1.001f);
 int i=x,j=y;float a=x-i,b=y-j;
 auto *q=ink+j*W+i;
 return (q[0]*(1-a)+q[1]*a)*(1-b)+(q[W]*(1-a)+q[W+1]*a)*b;
}
