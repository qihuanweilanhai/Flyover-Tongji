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
static RTCDevice dev;static RTCScene scene;static Tri *bg,*obj;static RTCScene detail;static int nt;
static Map maps[3];
static float sat(float x){return max(0.f,min(1.f,x));}
static float smooth(float t){t=sat(t);return t*t*(3-2*t);}
static int enc(float x){return max(16,min(235,int(x+.5f)));}
static float sq(float x){return x*x;}
static bool willow(const Tri&t){return t.a.m==9&&t.a.u>1.5f&&min({t.a.v,t.b.v,t.c.v})>.75f;}
static RTCScene make(Tri *ar,int n) {
 auto s=rtcNewScene(dev);rtcSetSceneFlags(s,RTC_SCENE_FLAG_ROBUST);auto g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,ar,0,sizeof(Vertex),n*3);
 Index *ind=(Index*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,sizeof(Index),n);
 for(int i=0;i<n;i++)ind[i]={3u*i,3u*i+1,3u*i+2};
 rtcCommitGeometry(g);rtcAttachGeometry(s,g);rtcReleaseGeometry(g);rtcCommitScene(s);return s;
}
static V *lights;static Cam *cams;
constexpr int W=3840,H=2160,U=W/2,F=W*H,TILE=60,NUM=H/TILE,G=4,WG=W/G,HG=H/G;
inline V ray(const Cam& c,float x,float y){return c.d+c.r*((x-W/2)/c.f)+c.u*((H/2-y)/c.f);}
inline V mix(V a,V b,float x){return a+(b-a)*x;}
struct Point {float x,y,q;};
struct Prim {V normal,tone;int mat;};
static vector<Prim> surfaces;
struct Facet{int id;float a,b,c,d,x,y,z,s,t;int l,r,bot,top;};
static vector<Facet> blocks[NUM];
struct Pixel {float depth;int id;};
static Pixel result[F];
struct Ink {float a,y,u,v;Ink operator+(Ink b)const{return {a+b.a,y+b.y,u+b.u,v+b.v};}Ink operator*(float s)const{return {a*s,y*s,u*s,v*s};}};
static Ink ink[F];
struct Probe {float visible,light,refl,dist;};
static Probe cloud[WG*HG];
static int left[HG],right_[HG];
static bool hit(RTCScene sc,V p,V d,float mind,float maxZ,RTCRayHit& h){
 h.ray.org_x=p.x;h.ray.org_y=p.y;h.ray.org_z=p.z;
 h.ray.dir_x=d.x;h.ray.dir_y=d.y;h.ray.dir_z=d.z;
 h.ray.tnear=mind;h.ray.tfar=maxZ;h.ray.mask=~0u;h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(sc,&h);return h.hit.geomID!=RTC_INVALID_GEOMETRY_ID;
}
static int sceneHit(V p,V d,float mind,float end,RTCRayHit&h,bool camera=false){
 for(int i=0;i<32;i++){
  if(!hit(scene,p,d,mind,end,h))return -1;
  const auto&t=bg[h.hit.primID];int m=t.a.m;
  if(camera || p.z<0.f){
   V point=p+d*h.ray.tfar;
   if((camera&&m==14)||(point.z<.24f&&fabsf(point.x+374.77f)<1.587f&&point.y>=487.36f&&point.y<495.22f)||(point.z<.244f && point.x>-401.6f&&point.x<-373.4f&&point.y>443.2f&&point.y<489.f)){
    mind=h.ray.tfar+.00044f;if(mind>=end)return -1;continue;
   }
  }
  if(m!=9&&m!=14)return h.hit.primID;
  float a=h.hit.u,b=h.hit.v,c=1-a-b;
  float u=t.a.u*c+t.b.u*a+t.c.u*b,v=t.a.v*c+t.b.v*a+t.c.v*b;
  if(maps[m==14?2:(u>1.5f)].sample(u,v)>(m==14?86:103))return h.hit.primID;
  mind=h.ray.tfar+.0005f;if(mind>=end)return -1;
 }
 return -1;
}
extern "C" void initH(Tri *a,int n,Tri*b,int m,V*l,Cam*c,Map*tex){
 mt19937 generator(292368);
 for(auto&v:mortar)v=((generator()>>6)*(1.f/33554432.f)-1.f);
 dev=rtcNewDevice("threads=2");
 bg=a;scene=make(a,n);obj=b;nt=m;detail=make(b,m);lights=l;cams=c;
 for(int i=0;i<3;i++)maps[i]=tex[i];
 for(int i=0;i<m;i++){
  const auto&t=obj[i];
  V n=(t.b.p-t.a.p).cross(t.c.p-t.a.p).unit();
  surfaces.push_back({n,t.a.rgb,(int)t.a.m});
 }
}
static void submit(int id,V A,V B,V C,const Cam&cam){
 auto a=cam.proj(A),b=cam.proj(B),c=cam.proj(C);
 float x=a.x,y=a.y,tmp=a.z;
 // Bound extreme projections too. A facade stretching behind the lens made
 // inverse depth interpolation unstable even before crossing the near plane.
 if(min({tmp,b.z,c.z})<.16f || max({abs(a.x-1920.f),abs(b.x-1920.f),abs(c.x-1920.f),abs(a.y-1080.f),abs(b.y-1080.f),abs(c.y-1080.f)})>6800.f){
  if(max({tmp,b.z,c.z})<.16f)return;
  // Sutherland–Hodgman clipping. A long facade can straddle the eye
  // plane well after its near end has passed the left edge of the image.
  // Use the original world coordinates to keep shared wall edges aligned.
  V work[2][16]={{A,B,C}};
  int count=3;
  const V planes[5]={cam.d,cam.d*(1921.f/cam.f)+cam.r,cam.d*(1921.f/cam.f)-cam.r,cam.d*(1081.f/cam.f)+cam.u,cam.d*(1081.f/cam.f)-cam.u};
  for(int h=0;h<5;h++){
   V *q=work[h&1],*r=work[(h&1)^1];
   float lim=h==0?.161f:0.f;
   int m=0;
   V before=q[count-1]; float e=(before-cam.p).dot(planes[h])-lim;
   for(int i=0;i<count;i++){
    V after=q[i]; float f=(after-cam.p).dot(planes[h])-lim;
    if((e>=0)!=(f>=0))r[m++]=before+(after-before)*(e/(e-f));
    if(f>=0)r[m++]=after;
    e=f;before=after;
   }
   if(m<3)return;
   count=m;
  }
  V*q=work[1];
  for(int i=1;i+1<count;i++){
   if(min({(q[0]-cam.p).dot(cam.d),(q[i]-cam.p).dot(cam.d),(q[i+1]-cam.p).dot(cam.d)})>.1605f) submit(id,q[0],q[i],q[i+1],cam);
  }
  return;
 }
 int l=max(0,int(floorf(min({x,b.x,c.x})))),r=min(W,int(ceilf(max({x,b.x,c.x}))));
 int top=max(0,int(floorf(min({y,b.y,c.y})))),bot=min(H,int(ceilf(max({y,b.y,c.y}))));
 if(l>=r||top>=bot)return;
 float area=(b.x-x)*(c.y-y)-(c.x-x)*(b.y-y);
 if(abs(area)<.00001f)return;
 float e=(c.y-y)/area,f=(x-c.x)/area,g=(y-b.y)/area,h=(b.x-x)/area;
 float u=1.f/b.z-1.f/tmp,v=1.f/c.z-1.f/tmp;
 Facet F0={id,e,f,g,h,x,y,1.f/tmp,u,v,l,r,bot,top};
 for(int j=top/TILE;j<=(bot-1)/TILE;j++)blocks[j].push_back(F0);
}
static void raster(const Cam& c){
 for(auto &b:blocks)b.clear();
 for(int i=0;i<nt;i++){
  auto&t=obj[i];
  submit(i,t.a.p,t.b.p,t.c.p,c);
 }
 #pragma omp parallel for num_threads(2) schedule(dynamic,1)
 for(int b=0;b<NUM;b++){
  int y0=b*TILE,y1=y0+TILE;
  fill(result+y0*W,result+y1*W,Pixel{0,-1});fill(ink+y0*W,ink+y1*W,Ink{});
  for(const Facet&q:blocks[b]){
   for(int y=max(y0,q.top);y<min(y1,q.bot);y++){
    Pixel *v=result+W*y;
    float m=y+.5f-q.y;
    for(int x=q.l;x<q.r;x++){
     float n=x+.5f-q.x;
     float s=q.a*n+q.b*m,t=q.c*n+q.d*m;
     if(s<-.000003f||t<-.000003f||s+t>1.000003f) continue;
     float z=q.z+s*q.s+t*q.t;
     if(z>v[x].depth){
      if(surfaces[q.id].mat==54){
       const auto&tri=obj[q.id];
       float u=(1-s-t)*tri.a.u+s*tri.b.u+t*tri.c.u;
       float v0=(1-s-t)*tri.a.v+s*tri.b.v+t*tri.c.v;
       if(maps[u>1.5f].sample(u,v0)<118)continue;
      }
      v[x]={z,q.id};
     }
    }
   }
  }
 }
}
static V skyColor(const V&d){return V{187.f,132.f,123.f}+V{33.f,8.f,-7.f}*d.z;}
static float reflect(V eye,V d,V n){
 V m=d-n*(2.f*d.dot(n));RTCRayHit h{};
 float distant=116.f+(72.f+22.f*m.z)*smooth((m.z+.16f)/.21f);int idx=sceneHit(eye,m,.09f,96.f,h);
 if(idx<0)return distant;
 auto &a=bg[idx].a;int mat=a.m;
 float foreground=mat==9?74.f+28.f*a.rgb.y:((mat==1||mat==2)?64.f+44.f*a.rgb.z:51.f+121.f*(a.rgb.x*.22f+a.rgb.y*.69f+a.rgb.z*.09f));
 return foreground+(distant-foreground)*smooth((h.ray.tfar-48.f)/48.f);
}
static void sight(const Cam& c,V sun){
 #pragma omp parallel for num_threads(2) schedule(dynamic,4)
 for(int j=0;j<HG;j++){
  int start=WG,end=0;
  for(int i=0;i<WG;i++){
   int x=i*G+G/2,y=j*G+G/2;auto &p=cloud[j*WG+i];
   auto s=result[y*W+x];
   if(s.id<0){p={-1,0,0,0};continue;}
   V d=ray(c,x+.5f,y+.5f);
   float t=1/s.depth;
   RTCRayHit h{};
   int id=sceneHit(c.p,d,.202f,t-.025f,h,true);
   if(id>=0){p={0,0,0,t};continue;}
   V a=c.p+d*t;auto prim=surfaces[s.id];
   V n=prim.normal;
   if(n.dot(d)>0)n=n*(-1.f);
   float facing=sat(n.dot(sun)),light=0;
   V off=a+n*.027f;
   if(facing>.003f&&!hit(detail,off,sun,.018f,70,h)&&sceneHit(off,sun,.02f,80,h)<0)light=1;
   float refl=prim.mat==1||prim.mat==3?reflect(off,d,n):128.f;
   p={1,light,refl,t};
   start=min(start,i);end=max(end,i+1);
  }
  left[j]=start;right_[j]=end;
 }
}
static inline float seam(float s,float w){
 float t=abs(s-roundf(s));return sat((w-t)*184.f+.5f);
}
static inline float noise(V p){
 return sinf(p.x*3.76f+p.y*5.74f+p.z*.741f)*cosf(p.z*1.087f+p.y*1.35f)+.72f*sinf(p.y*8.19f+p.x*11.6f-p.z*.382f);
}
static inline V shade(V p,V n,V d,const Prim&prim,V sun,float key,float refl,float dist){
 float z=p.z;
 float nv=abs(n.dot(d));float ct=sat(n.dot(sun));
 float up=n.z;
 float ambient=(.716f+.148f*smooth((z+.06f)/9.8f)+.113f*up);
 float contrast=.57f*key*sqrtf(ct);
 float nlit=ambient+contrast;
 float Y=prim.tone.x,U=prim.tone.y,V0=prim.tone.z;
 float glass,fresnel;
 int m=prim.mat%20;
 float nl=0.;
 if(m==1||m==3){
  // Simulated glazing, alternating transparent and partially drawn interiors.
  fresnel=1-sat(nv);fresnel=fresnel*fresnel;
  float coeff=.307f+.18f*fresnel+.168f*sat(2*d.z+.24f);
  glass=Y*.73f+12.f*key+4.8f*sinf(z*1.496f+.35f)+5.f*noise(p)*.39f;
  Y=glass+(refl-glass)*coeff+12.f*fresnel;
  Y+=19.f*sat(d.z+.26f);
  if(m==3)Y+=7.f;
  U=6.2f+.032f*(Y-89.f)+.5f*noise(p);
  V0=-7.4f-.03f*(Y-89.f);
 }else if(m>=6){
  // Metric, contact-filtered fine granite setts, radial stone inlay and slot drain.
  float x=p.x+388.73f,y=p.y-456.32f,r=sqrtf(x*x+y*y);
  float pixel=max(.006f,.000406f*dist/max(.089f,nv));
  auto lines=[](float u,float size,float thickness,float px){
   float t=abs(u-roundf(u/size)*size);
   return sat((thickness+.5f*px-t)/px)*min(1.f,2.f*thickness/px)*(1-smooth((px/size-.44f)/.85f));
  };
  float a=.963f*x-.2695f*y,b=.2695f*x+.963f*y;
  float grit=tile(a*39.2f,b*42.9f)*3.1f+tile(a*6.01f,b*7.6f)*2.4f+tile(a*.77f,b*1.23f)*3.f;
  if(m==6||m==7){
   float size=m==6?.132f:.682f;
   float grout=lines(a,size,.005f,pixel*.55f)+lines(b,size,.005f,pixel);
   float val=(m==6?10.f:6.3f)*tile(floorf(a/size),floorf(b/size));
   Y+=val-grout*27.f+grit;
   if(m==6){
    float t=atan2f(x,y);
    float ap=abs(r-5.036f);
    if(r<5.736f){
     float sector=t*(20.f/3.141593f),k=floorf(sector);
     float wedge=floorf(r*1.485f);
     float f=tile(k,wedge);
     float inside=161.f+f*9.1f+grit-20.f*(lines(r,.6734f,.005f,pixel)+lines(sector,1.f,.007f,pixel*.84f));
     if(r>5.17f)inside=147.f+f*6+grit-13.f*lines(sector,1.f,.006f,pixel*.83f);
     if(r<1.f)inside=153.f+grit;
     Y+=(inside-Y)*smooth((5.736f-r)/pixel);
     float drain=smooth(.5f+(.126f-ap)/pixel);
     Y=Y+(76.f+19.f*lines(400.f*t,6.283f,.82f,pixel*81.f)+grit-Y)*drain;U-=6.6f*drain;V0+=8.3f*drain;
    }
    Y-=22.f*expf(-abs(r-8.17f)*8.f);
   }
   if(prim.mat==27){
    // Recessed joints and accumulated dirt on the plaza-side paving.
    Y+=2.3f*tile(x*.37f,y*.37f)-11.f*lines(b,.682f*6.f,.019f,pixel);
    if(p.y>485)Y-=8.5f;
    Y-=14.f*sat(1-abs(sqrtf(sq(p.x+392.6f)+sq(p.y-491.14f))-10.8f)*1.38f);
    if(p.y>507.62f){
     float dx=p.x+377.15f,dy=p.y-509.f;
     Y-=7.f*smooth((dy-4.f)/5.f);
    }
    U+=2.4f;V0-=1.72f;
   }else if(m==7){
    float belt=abs(r-10.815f);
    Y-=smooth((.255f-belt)/pixel)*13.f;
    Y-=10.f*lines(r-10.462f,5.82f,.023f,pixel);
    Y+=(4.f+7.f*(1.f-key));V0-=2.8f;U+=2.1f;
    // Contact under visitors and under the cantilever.
    for(V person: {V{-379.7f,471.89f,0},V{-379.79f,470.86f,0},V{-379.19f,472.81f,0},V{-383.91f,470.1f,0},V{-381.05f,464.32f,0}}){
     float ax=p.x-person.x,ay=p.y-person.y;
     Y-=32.f*sat(1-(ax*ax*6.f+ay*ay*10.f))+10.f*sat(1-((ax-.17f)*(ax-.17f)*2.f+ay*ay*3.f));
    }
    Y-=15.f*sat(1-abs(sqrtf(sq(p.x+392.6f)+sq(p.y-491.14f))-10.8f)*1.22f);
    Y-=21.f*expf(-abs(abs(x)-1.99f)*4.f)*sat(y-6.f)*sat(17.4f-y);
   }
  }else if(m==9||m==10||m==8){
   Y+=grit-((y<12&&r<10.6f)?lines(atan2f(x,y)*r,1.27f,.006f,pixel):lines(x,.87f,.006f,pixel))*21.f;
   if(m==8)Y-=17.f;
  }else{
   float u=p.x*n.y-p.y*n.x;
   Y+=tile(u*6.5f,z*3.f)*3.8f-14.f*(lines(u,.92f,.006f,pixel)+lines(z,.46f,.005f,pixel));
  }
  if(m==11)Y-=10.f*sat((.33f-z)*1.2f);
  float buried=1.f-smooth((z+2.73f)/2.31f);
  float pit=(1-smooth((abs(x)-1.64f)/.21f))*smooth((y-7.6f)/1.3f)*(1-smooth(y-16.5f));
  float ao=1.f-.26f*buried-.23f*pit*(.3f+buried);
  Y*=ao*(.687f+.127f*up+.415f*sqrtf(ct)*key);
  U+=4.65f-6.3f*key;V0-=2.74f-1.93f*key;
 }else if(m==5){
  Y=(Y+3.f*cosf(z*69.f))*(.887f+.133f*key)+6.f;
  U=2.84f;V0=-4.1f;
 }else if(m==2){
  float q=sat((sun-d).unit().dot(n));float q2=q*q;q2*=q2;q2*=q2;q2*=q2;
  Y=Y*(.68f+.064f*up+.52f*key*sqrtf(ct)+.127f*smooth(z/11.f))+38.f*q2*key+8.f*(1.f-nv);
  U+=3.2f-key*4.9f;V0-=1.3f-key*2.9f;
 }else{
  float f=clamp(dist/78.f,0.f,1.f);
  float u=p.x*.756f+p.y*1.193f;
  float blotches=tile(2.4f*u,1.16f*z);
  float streak=tile(8.57f*u,.38f*z)+.42f*tile(18.f*u,.517f*z);
  float pits=tile(32.f*u,27.37f*z);
  nl=1.41f*noise(p)+3.15f*blotches+4.42f*streak+4.01f*pits;
  if(m==0&&p.z>1.3f&&p.x<-406.f)nl=nl*1.14f-7.0f;

  if(m==0&&Y>111&&abs(n.z)<.2f){
   float h=seam(z/.778f,.0062f);
   float l=seam((p.x*n.y-p.y*n.x)/1.121f,.004f);
   nl-=(h*8.f+l*6.f)*(1-.81f*f);
  }
  Y=Y*nlit+nl;
  U+=5.8f-8.f*key;V0-=3.6f-2.3f*key;
 }
 // Dim reflected daylight in the covered turn. A narrow stone plinth follows both walls.
 if(prim.mat>=20 && z<0.f){
   float x=p.x+385.62f,y=p.y-476.27f;
   float along=p.y-487.38f;
   float enter=smooth((p.y-470.55f)/4.98f),leave=smooth((along+2.28f)/4.89f);
   float shade=enter*(1.f-leave);
   float foot=(1.f-smooth((z+2.608f)/.38f))*(1.f-abs(n.z));
   Y=Y*(1.f-.41f*shade-.17f*foot)+9.6f*shade;
   U-=shade*3;V0+=shade*4;
 }
 if(prim.mat>=20 && p.z>=0){
   // Indirect skylight in the court, closer to the adjacent shaded pavement.
   float shade=1.f-key;
   U+=.84f*shade;V0-=3.96f*shade;
   if(prim.mat==27)Y+=9.f*shade;
   if(prim.mat==31)Y+=13.f*shade;
   if(prim.mat==20 && p.z>.30f)Y+=17.f;
 }
 if(prim.mat==7){
  float u=abs(p.x+374.77f),v=p.y-487.38f;
  Y-=29.f*expf(-max(.0f,u-1.765f)*3.f)*smooth(v+.55f)*smooth(8.12f-v);
 }
 if(prim.mat==27 && p.y>515.f){
   float v=smooth((p.y-521.6f)/14.2f);
   Y+=v*(17.f+5.4f*tile(p.x*1.21f,p.y*1.08f));
   Y-=v*16.f*sat((.036f+.018f-abs(remainderf(p.y-538.74f,5.54f)))/.036f);
   U+=v*1.75f;V0-=v*1.5f;
 }
 if(prim.mat>=40 && prim.mat<=50 && p.y>535.f){Y=Y*.76f+30.f;U=4;V0=-3;}
 
 if(prim.mat==53||prim.mat==54){
  float delta=p.x+384.f,q=p.y-470.f;
  float l=tile(delta*6.f+z*9.f,q*6.f-z*5.f);
  float a=tile(delta*19.f+z*11.f,q*14.f-z*9.f);
  float w=tile(delta*36.f+z*31.f,q*35.f-z*32.f);
  float pix=dist/1680.f;
  float organic=l*12.f+a*17.f*(1-smooth((pix-.030f)/.051f))+w*16.f*(1-smooth((pix-.017f)/.035f));
  float lit=.67f+.29f*key+.11f*n.z;
  float tip=sat(1.f-(1.16f-z)*.6f);
  float core=prim.tone.x;
  Y=18.f+lit*(core+organic*1.21f)*(.57f+.50f*tip);
  U=prim.tone.y*(.26f+.58f*key)+1.1f+a*1.5f;
  V0=prim.tone.z*(.41f+.50f*key)-1.6f+l*1.35f;
 }
 // Warm indirect light, milled stone under a softly shaded planted edge.
 if(prim.mat>=20 && prim.mat<53 && p.y>487.f && p.y<538.48f){
   float u=abs(p.x+374.77f),v=p.y-487.38f;
   float density=expf(-max(0.f,1.595f-u)*3.12f);
   float stair=smooth((v+.04f)*3.f)*smooth((8.04f-v)*3.f);
   float tread=1.f-smooth((u-1.45f)*5.f);
   if(z<.23f){
     float ambientOcclusion=(.13f*density*stair+.105f*expf(-abs(u-1.84f)*2.55f));
     Y=Y*(1.f-ambientOcclusion)+6.f*(1-key)*tread;
     U-=1.55f*(1.f-key);V0+=1.3f*(1.f-key);
   }
   if(prim.mat==22){Y=Y*.81f+19.7f;U*=.6f;V0*=.8f;}
   if(z>.206f && z<.212f && p.y>495.5f && p.y<496.07f){
     float relief=tile(p.x*21.65f,p.y*18.11f)*3.f;
     Y+=relief*(1.f-smooth((dist-38.f)/42.f));
   }
 }
 // Diffuse bounce from the light stone court. Blades remain attached
 // to world space and the high-frequency component rolls off with range.
 if((prim.mat==53||prim.mat==54) && p.y<491.f){
   float sparkle=tile(p.x*3.79f+z*.93f,p.y*3.86f);
   float upcrop=smooth((z-.61f)*.96f);
   Y+=4.f+upcrop*(6.f+sparkle*4.2f)+2.8f*max(0.f,up);
   U-=1.9f*upcrop; V0-=1.75f*upcrop;
 }
 if(prim.mat==7 && p.y>479.f && p.y<486.f){
   float edge=min(max(max(-384.6f-p.x,p.x+380.09f),482.89f-p.y),
                  min(max(max(-376.66f-p.x,p.x+374.91f),481.33f-p.y),
                      max(max(-382.81f-p.x,p.x+373.27f),484.90f-p.y)));
   Y-=20.f*expf(-max(edge,0.f)*3.5f)*smooth((p.y-479.f)*.96f);
 }
 if(prim.mat==31 && p.y>485.f && p.y<501.5f){
   float seam=abs(remainderf(z-.405f,.388f));
   float offset=abs(n.x)>.5f?p.y-487.38f:p.x+374.77f;
   float joint=abs(remainderf(offset,1.078f));
   float blur=.004f+dist*.00038f;
   Y-=(sat((.0048f+blur-seam)/(2.f*blur))+sat((.0054f+blur-joint)/(2.f*blur)))*12.f;
   Y-=14.f*expf(-max(.0f,z-.23f)*8.f);
 }
 if(prim.mat==29 && p.y>495.48f && p.y<496.11f && z>.208f && z<.211f){
   float a=remainderf(p.x+374.77f,.068f),b=remainderf(p.y-495.555f,.065f);
   Y+=15.f*(sat(.54f-23.f*(sqrtf(a*a+b*b)-.016f))-.28f)*(1.f-smooth(dist/29.f));
 }
 if(prim.mat==32){Y=prim.tone.x;U=-10;V0=8;}
 float haze=smooth(dist/188.f)*.42f;
 float bright=Y>209.f?209+23.f*(1.f-1.f/(1.f+(Y-209.f)*.048f)):Y;
 return {min(232.f,max(22.f,bright*(1-haze)+haze*184.f)),128+U*(1-haze),128+V0*(1-haze)};
}
static void paint(const Cam& c,V sun,int frame){
 #pragma omp parallel for schedule(dynamic,8) num_threads(2)
 for(int y=0;y<H;y++){
  int J=y/G;
  int xmin=max(0,(left[J]-2)*G),xmax=min(W,(right_[J]+2)*G);
  if(xmin>=xmax)continue;
  int j=clamp((y-G/2)/G,0,HG-2);float t=sat((y-G/2-j*G)*(1.f/G));
  for(int x=xmin;x<xmax;x++){
   auto pix=result[y*W+x];
   if(pix.id<0)continue;
   int i=clamp((x-G/2)/G,0,WG-2);float s=sat((x-G/2-i*G)*(1.f/G));
   auto &prim=surfaces[pix.id];
   V d=ray(c,x+.5f,y+.5f),n=prim.normal;
   if(n.dot(d)>0)n=n*(-1.f);
   float z=1/pix.depth;
   float key=0,refl=0,vis=0,tot=0,real=0;
   for(int k=0;k<4;k++){
    auto pr=cloud[(j+(k>>1))*WG+i+(k&1)];
    if(pr.visible<0)continue;
    float wt=((k&1)?s:1-s)*((k&2)?t:1-t);
    tot+=wt;
    if(pr.visible==0)continue;
    vis+=wt;key+=wt*pr.light;refl+=wt*pr.refl;
   }
   if(vis<.001f)continue;
   V color=shade(c.p+d*z,n,d.unit(),prim,sun,key/vis,refl/vis,z);
   // Preserve the original oblique, polished north-east facing glass.
   // Fade back on the opaque pier before reaching that facade.
   float worldY=c.p.y+d.y*z;
   float worldX=c.p.x+d.x*z;
   float a=vis/tot;
   if(prim.mat>=20 && worldY>483.651f && worldY<487.367f && (c.p.z+d.z*z)<-.093f)continue;
   if(prim.mat>=20){
    a*=smooth((frame-5040)/30.f)*smooth((5280-frame)/3.f);
   }else if(prim.mat>=6){
    a*=smooth((worldX+402.f)/3.f)*smooth((-374.7f-worldX)/3.1f)*smooth((worldY-445.f)/3.8f)*smooth((487.f-worldY)/6.4f);
    if(prim.mat==7) a*=smooth((-375.05f-worldX+.215f*(worldY-462.f))/3.88f)*(.42f+.58f*smooth((478.f-worldY)/11.f));
   }else if(worldX>-395.f)a*=smooth((483.2f-worldY)*.723f);
   if(prim.mat<20)a*=smooth((5220-frame)/22.f);
   if(a<.001f)continue;
   ink[y*W+x]={a,a*color.x,a*color.y,a*color.z};
  }
 }
}
static inline Ink tap(float x,float y){
 x=clamp(x,.0f,W-1.001f);y=clamp(y,.0f,H-1.001f);
 int i=x,j=y;float a=x-i,b=y-j;
 auto *q=ink+j*W+i;
 return (q[0]*(1-a)+q[1]*a)*(1-b)+(q[W]*(1-a)+q[W+1]*a)*b;
}
static void blend(B*buf,const Cam& c,const Cam& prev,float weight,float bloomPresence,int ktime){
 static float msk[WG*HG];
 if(bloomPresence>0.f){
  #pragma omp parallel for num_threads(2) schedule(static)
  for(int j=0;j<HG;j++)for(int i=0;i<WG;i++){
   int cc=F+j*(G/2)*U+i*(G/2);float a=0;
   for(int y=max(-3,-j*2);y<=min(3,1079-j*2);y+=3)for(int x=max(-3,-i*2);x<=min(3,1919-i*2);x+=3){
    int p=cc+y*U+x;
    a+=sat((buf[p+F/4]-129.5f)*.33f)*sat((129.f-buf[p])*.32f);
   }
   msk[j*WG+i]=smooth(a*.33f);
  }
 }
 #pragma omp parallel for num_threads(2) schedule(dynamic,4)
 for(int j=0;j<H;j+=2){
  int J=j/G;
  for(int i=2*max(0,(left[J]-1)*(G/2));i<min(W,(right_[J]+1)*G);i+=2){
   int pos=j*W+i;float opacity=ink[pos].a+ink[pos+1].a+ink[pos+W].a+ink[pos+W+1].a;
   if(opacity<=.02f)continue;
   float depth=max({result[pos].depth,result[pos+1].depth,result[pos+W].depth,result[pos+W+1].depth});
   if(depth<.001f)continue;
   V p=c.p+ray(c,i+1.f,j+1.f)*(1/depth);
   V b=prev.proj(p);
   float dx=i+1-b.x,dy=j+1-b.y;
   float vel=sqrtf(dx*dx+dy*dy);
   float r=.304f*min(1.f,136/max(1.f,vel));dx*=r;dy*=r;
   int ns=clamp(int(vel*r*.77f)+1,2,10);
   float mw=weight;
   if(p.z<14.f&&bloomPresence>0){
    int cc=F+(j>>1)*U+(i>>1);
    auto &u=buf[cc],&v=buf[cc+F/4];
    float Y=(buf[pos]+buf[pos+1]+buf[pos+W]+buf[pos+W+1])*.25f;
    float bloom=smooth((v-128.f)*.246f)*smooth((129.f-u)*.29f)*smooth((Y-70.f)*.018f)*smooth((14.f-p.z)*.33f);
    float rose=msk[j/G*WG+i/G];
    bloom=max(bloom, smooth((v-128.2f)*.30f)*smooth((131.f-u)*.25f)*smooth((Y-99.f)*.035f)*smooth((13.7f-p.z)*.43f));
    // The long lens sees warm ground behind the last flowers. Confine the key to the moving blossom edge.
    float t0=ktime-5079.f;
    float edge=t0<0?502.f+t0*92.f:502.f+t0*(119.f+min(12.f,t0)*6.42f);
    float front=smooth((i-edge)/156.f);
    if(p.z<1.36f){
     float pink=smooth((v-131.8f)*.48f)*smooth((130.f-u)*.25f);
     bloom*=pink;
    }
    if(p.z>4.85f && ktime>5080)front*=smooth((j-1040.f-(ktime-5081)*108.f)/185.f);
    bloom*=bloomPresence*rose*front;
    mw*=(1.f-bloom);
   }
   float mul=mw/(1+2*ns);
   float alpha=0.f,green=0,red=0;
   for(int h=0;h<4;h++){
    int x=i+(h&1),y=j+(h>>1);
    Ink sample={};
    for(int s=-ns;s<=ns;s++){
     float t=s*(1.f/ns);
     float q=.238f*((s%2==0)?1.f:-1.f);
     sample=sample+tap(x+t*dx+q,y+t*dy+.203f*((s%3)-.1f));
    }
    float w=mul;
    auto &v=buf[x+y*W];
    v=enc(v+w*(sample.y-v*sample.a));
    alpha+=sample.a*w;green+=sample.u*w;red+=sample.v*w;
   }
   int cc=F+(j>>1)*U+(i>>1);
   auto &u=buf[cc],&v=buf[cc+F/4];
   u=enc(u+(green-alpha*u)*.25f);v=enc(v+(red-alpha*v)*.25f);
  }
 }
}
extern "C" void drawH(int k,B*buf){
 double start=omp_get_wtime();
 auto c=cams[k];
 float weight=smooth((k-4950)/36.f);
 raster(c);
 double a=omp_get_wtime();
 sight(c,lights[k]);double b=omp_get_wtime();
 paint(c,lights[k],k);double d=omp_get_wtime();
 blend(buf,c,cams[k-1],weight,smooth((5096-k)*.108f),k);
 if(getenv("LH"))fprintf(stderr,"%d raster %.3f sense %.3f paint %.3f blend %.3f total %.3f\n",k,a-start,b-a,d-b,omp_get_wtime()-d,omp_get_wtime()-start);
}

#include "raytrace.inc"
