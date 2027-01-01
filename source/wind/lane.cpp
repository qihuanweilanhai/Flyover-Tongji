#include "engine.hh"
static RTCDevice device;
static RTCScene set;
static Map maps[3];
static Tri *fg;
static V normSun;
static int nt;
static float Z[F];
struct Properties{V normal;float sun,ambient;};
static std::vector<Properties> props;
void alphaTest(const RTCFilterFunctionNArguments* a) {
 auto ar=(Tri*)a->geometryUserPtr;
 for(unsigned i=0;i<a->N;i++){
  if(!a->valid[i]) continue;
  const auto&t=ar[RTCHitN_primID(a->hit,a->N,i)];
  if(t.a.m!=9.f && t.a.m!=14.f) continue;
  float b=RTCHitN_u(a->hit,a->N,i),c=RTCHitN_v(a->hit,a->N,i);
  float u=t.a.u+(t.b.u-t.a.u)*b+(t.c.u-t.a.u)*c,v=t.a.v+(t.b.v-t.a.v)*b+(t.c.v-t.a.v)*c;
  if(maps[t.a.m==14?2:u>1.5f].sample(u,v)<106)a->valid[i]=0;
 }
}
static void put(Tri *ar,int n,int id) {
 auto g=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,ar,0,sizeof(Vertex),n*3);
 Index *ind=(Index*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,sizeof(Index),n);
 for(int i=0;i<n;i++)ind[i]={3u*i,3u*i+1,3u*i+2};
 rtcSetGeometryMask(g,1u<<id);rtcSetGeometryUserData(g,ar);rtcSetGeometryIntersectFilterFunction(g,alphaTest);rtcSetGeometryOccludedFilterFunction(g,alphaTest);
 rtcCommitGeometry(g);rtcAttachGeometryByID(set,g,id);rtcReleaseGeometry(g);
}
static inline RTCRay ray0(V p,V d,float end){
 return RTCRay{p.x,p.y,p.z,.0012f,d.x,d.y,d.z,0.f,end,~0u,0,0};
}
static inline float openSky(V p,V d,float end=88){
 RTCRay r=ray0(p,d,end);rtcOccluded1(set,&r);return r.tfar>0;
}
constexpr int NW=1400,NH=2880;
static float ground[NW*NH],occl[NW*NH],depth[NW*NH];
static float shadow(float* T,V p){
 float x=clamp((p.x+124.f)*31.f,0.f,NW-1.01f),y=clamp((p.y-780.f)*31.f,0.f,NH-1.01f);
 int ix=x,iy=y; x-=ix;y-=iy;
 float *M=T+ix+iy*NW;
 return (M[0]*(1-x)+M[1]*x)*(1-y)+(M[NW]*(1-x)+M[NW+1]*x)*y;
}
void blur(float *a,int R){
 #pragma omp parallel for schedule(static)
 for(int j=0;j<NH;j++)for(int i=0;i<NW;i++){
  float v=0;int div=0;
  for(int k=max(-i,-R);k<=min(NW-i-1,R);k++){int w=R+1-abs(k);v+=a[j*NW+i+k]*w;div+=w;}
  depth[j*NW+i]=v/div;
 }
 #pragma omp parallel for schedule(static)
 for(int j=0;j<NH;j++)for(int i=0;i<NW;i++){
  float v=0;int div=0;
  for(int k=max(-j,-R);k<=min(NH-j-1,R);k++){int w=R+1-abs(k);v+=depth[(j+k)*NW+i]*w;div+=w;}
  a[j*NW+i]=v/div;
 }
}
extern "C" void initH(Tri*bg,int n,Tri*a,int m,V*l,Cam*c,Map*tex) {
 device=rtcNewDevice("threads=2");
 set=rtcNewScene(device);rtcSetSceneFlags(set,RTC_SCENE_FLAG_ROBUST);
 fg=a;nt=m;lights=l;cams=c;normSun=l[5632];
 for(int i=0;i<3;i++)maps[i]=tex[i];
 mt19937 r(5861);for(float&v:mortar)v=((r()>>6)*(1.f/33554432.f)-1.f);
 put(bg,n,0);put(fg,nt,1);
 rtcCommitScene(set);props.resize(m);
 // World-space ambient and direct light. No frame-dependent noise patterns.
 #pragma omp parallel for schedule(dynamic,96)
 for(int i=0;i<m;i++){
  Tri&t=a[i]; V p=(t.a.p+t.b.p+t.c.p)*(1.f/3), N=(t.b.p-t.a.p).cross(t.c.p-t.a.p).unit();
  float s=0,ao=0;
  if(t.a.m==9){
   for(int j=0;j<4;j++){
    V x=p*.68f+(j==0?t.a.p:j==1?t.b.p:j==2?t.c.p:p)*.32f;
    s+=openSky(x+normSun*.008f,normSun)*.25f;
   }
   for(int j=0;j<3;j++){
    float u=i*2.319f+j*2.09f;
    V D=V{cosf(u),sinf(u),.86}.unit();ao+=openSky(p+D*.02,D,2.4f)/3;
   }
  }
  props[i]={N,s,ao};
 }
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<NH;j++){
  for(int i=0;i<NW;i++){
   int k=j*NW+i;
   V p={-124+i/31.f,780+j/31.f,.127f};
   ground[k]=openSky(p,normSun);
   float r=tile(i,j)*3.14159f;
   V d={cosf(r)*.865f,sinf(r)*.865f,.503f};
   occl[k]=openSky(p,d,.57f)+openSky(p,V{-d.x,-d.y,.65f},2.7f);
  }
 }
 blur(ground,2);blur(occl,5);
}
static inline float stripe(float x,float w,float p){
 return sat((w+.5f*p-abs(x))/p)*min(1.f,2.f*w/p);
}
static inline float line(float x,float size,float w,float p){
 return stripe(x-roundf(x/size)*size,w,p)*(1-smooth(p/size-.41f));
}
static inline V pave(V p,float px) {
 float u=-.05097789f*(p.x+92.9f)-.99869978f*(p.y-827.f),v=-.99869978f*(p.x+92.9f)+.05097789f*(p.y-827.f);
 float x=p.x,y=p.y;
 float sun=shadow(ground,p),occ=shadow(occl,p);
 float g=tile(x*1.7f,y*1.7f)+.62f*tile(x*5.3f,y*5.3f)+.32f*tile(x*16.f,y*16.f);
 float joint=line(u,.59,.009f,px)+line(v,.59,.008f,px);
 float tint=tile(floorf(u/.59f),floorf(v/.59f));
 float band=max(line(v-.06f,3.54f,.11f,px),line(u-.12f,3.54f,.101f,px));
 float groove=max(line(v,3.54f,.017f,px),line(u,3.54f,.015f,px));
 float d=8.78f*tint*(1-smooth((px-.16f)*2.1f))+g*3.4f-45*joint+16*band-40*groove;
 float red=1-smooth((v-10)*.29f);
 V A={211+d,195.5f+d-2.8f*red,177+d-3.f*red};
 // The band turns around the three-storey wing. Bound the shadow density at the glass line.
 float edge=(u>37.8f?sqrtf(sq(u-37.81f)+sq(v+5.102f))-5.13f:v);
 if(edge<3.65f && u>25.8f&&u<46.1f){
   float t=smooth((2.47f-edge)/.16f)*smooth((u-25.8f)*5);
   A=mix(A,{96.f+g*9,114.f+g*9,58.f+g*9},t);
   A=mix(A,{188+d*.26f,182+d*.26f,168+d*.26f},stripe(edge-2.52f,.14f,px));
 }
 if(u>29&&u<36) A=mix(A,{217,212,197},line(u-.43f,2.832,.036,px)*smooth((v-3)*3)*smooth((11-v)*3));
 float grate=stripe(v-4.19f,.086f,px)*smooth((21.f-abs(u))*1.9f);
 A=mix(A,{100+d*.53f,94+d*.53f,83+d*.53f},grate*.76f);
 // Brick court. Discrete joints and
 // repeating darker accents integrate over the footprint of each camera sample.
 float ix=x+.021f*(827.f-y)+105.53f,iy=y+.021f*x;
 float pitch=.185f,block=.925f;
 float coverage=smooth((y-782.f)/3.85f)*smooth((v-2.35f)*1.38f);
 float a=tile(floorf(ix/pitch),floorf(iy/pitch));
 float banding=max(line(ix,block,.0082f,px),line(iy,block,.0082f,px));
 float course=sat(line(ix,pitch,.0066f,px)+line(iy,pitch,.0066f,px));
 float inset=stripe(ix-roundf(ix/1.85f)*1.85f,.085f,px)*stripe(iy-roundf(iy/1.85f)*1.85f,.085f,px);
 float brickTone=(9.3f*a-49.f*course)*(1-smooth(px/.19f-.21f))-18*banding-33.f*inset;
 brickTone+=tile(ix*1.8f,iy*1.8f)*3.f+tile(ix*.39f,iy*.39f)*4.f;
 float seam=min(abs(ix+3.23f),abs(ix-3.23f));
 brickTone-=stripe(seam,.022f,px)*38.f;
 V brick=V{195.f,172.5f,159.f}+V{1,1,1}*brickTone;
 A=mix(A,brick,coverage);
 float f=.65f+.361f*sun+.076f*(occ-1.69f);
 if((x>-115&&x<-108)||(x>-102.7&&x<-96.3)){
   const float west[]={793.1f,796.2f,799.5f,805.7f,808.6f,812.1f,815.4f,818.5f,825.9f,829.2f,835.9f,839.2f,845.7f,848.6f};
   const float east[]={807.5f,810.9f,841.4f,844.7f,848.f,851.3f};
   bool left=x<-105;auto& cx=x;
   float dx=abs(cx+(left?111.35f:99.45f)),dy=200.f;
   if(left){for(float p:west)dy=min(dy,abs(p-y));}
   else {for(float p:east)dy=min(dy,abs(p-y));}
   f*=1.f-.55f*smooth((2.58f-dx)*1.36f)*smooth((1.35f-dy)*1.95f);
 }
 f*=1.f-.21f*smooth((y-857.00f)*.47f)*smooth((-93.25f-x)*5.f);
 return {A.x*f-7*(1-sun),A.y*(f+.025f)+4*(1-sun),A.z*(f+.054f)+16*(1-sun)};
}
static inline Ink trace(V origin,V d,float pixel,float &z){
 RTCRayHit r{};r.ray=ray0(origin,d,415.f);r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(set,&r);
 if(r.hit.geomID!=1)return {};
 int id=r.hit.primID;
 const Tri&t=fg[id];const auto&prop=props[id];V n=prop.normal;
 z=r.ray.tfar;V p=origin+d*z; V rgb=t.a.rgb;int m=t.a.m;
 if(m==21){
  rgb=pave(p,pixel*z/max(.21f,-d.z));
 }else if(m==9){
  float sun=prop.sun;
  float a=.385f+.198f*prop.ambient+.435f*sun+.188f*sun*abs(n.dot(normSun))+.054f*sat(p.z*.1f)+.086f*tile(p.x*6,p.y*6);
  rgb=rgb*(a*255.f)+V{14*sun,13*sun,15+4*(1-sun)};
 }else{
  if(n.dot(d)>0)n=n*-1;
  float a=n.dot(normSun);
  float s=a>0?openSky(p+n*.004f,normSun):0;
  float lumin=.617f+.107f*n.z+.466f*s*sqrtf(max(0.f,a));
  float g=tile(p.x*3,p.y*3+p.z);
  if(m==22){
   float r=.5f*tile(p.x*2,p.z*3)+.5f*g;
   rgb=V{224,222,221}*(.730f+.277f*s+.026f*r);
  }else{
   if(m==23||m==26){
     float fres=.077f+.51f*sq(1.f-sat(-d.unit().dot(n)));
     V r=d.unit()-n*(2.f*d.unit().dot(n));
     float sky=smooth(.54f+r.z*1.47f);
     V env=mix({50,58,53},{134,159,174},sky);
     float amount=m==23?.145f+.64f*fres:.041f+.33f*fres;
     if (p.y>858 && m==23) {
       float canopy=.36f*tile(r.x*8.f+p.x*.4f,r.z*9.f+p.z*.42f)+.25f*tile(p.x*.73f,p.z*.81f);
       float horizon=smooth((p.z-3.5f)*.18f+r.z*3.f+.17f*canopy);
       env=mix({41.f+9*canopy,53.f+14*canopy,52.f+9*canopy},{151,168,187},horizon);
       amount+=.14f;
       rgb=rgb*(.80f+.14f*tile(p.x*.71f,p.z*1.8f));
     }
     float spec=smooth((r.dot(normSun)-.908f)*11.f)*(.29f+.71f*s);
     rgb=mix(rgb*(255.f*lumin)+V{7,8,11},env,amount)+V{36.f,34.f,31.f}*spec;
   }else if(m==25){
     rgb=rgb*189+V{4,5,6};
   }else if(id<2420 && rgb.x<.23f && rgb.z>rgb.x+.025f){
     // Soft tree tint on the deeply recessed pane, with angle-dependent sky.
     V reflected=d-n*(2*d.dot(n));float f=sq(1-sat(-n.dot(d.unit())));
     rgb=rgb*178+V{12,14,15}*(.5f+f+.17f*g)+V{0,4,2}*(1-s);
   }else rgb=rgb*(255.f*lumin)+V{4,5,8}+V{1,1,1}*(3*g);
  }
 }
 float distance=z*d.len();
 float haze=.026f+.19f*smooth((distance-22)/243);
 rgb=mix(rgb,{215,223,238},haze);
 float Y=(.2126f*rgb.x+.7152f*rgb.y+.0722f*rgb.z);
 float a=1;
 if(m==21){a=smooth((p.y-782.f)/3.f); if(p.x< -119.f&&p.y<850)a*=smooth((p.y-847.f)/2.f);}
 if(m==22)a=smooth((7.9f-p.z)/1.03f);
 return Ink{1,16+.858824f*Y,128+.4734f*(rgb.z-Y),128+.5578f*(rgb.x-Y)}*a;
}
static inline bool overlap(V a,V b,V from, V inv,float limit){
 V lo=a-from,hi=b-from;
 float x=lo.x*inv.x,y=lo.y*inv.y,z=lo.z*inv.z,i=hi.x*inv.x,j=hi.y*inv.y,k=hi.z*inv.z;
 return min({max(x,i),max(y,j),max(z,k),limit})>=max({min(x,i),min(y,j),min(z,k),0.f});
}
struct Bounds {V a,b;};
const Bounds vols[]={
 {{-95.15,848.9,.018},{-78.95,872.8,1.18}},
 {{-121,787,.04},{-105,839,22.2}},
 {{-115,790,.02},{-95,855,11}},
 {{-123.7,847,.015},{-90.68,860.13,14.76}},
 {{-119,782,.03},{-91.5,857,.28}},
 {{-100.2,782,.02},{-91,848.6,5.42}},
 {{-116.1,798,.08},{-105.5,810,10.8}},
 {{-118.1,809,.08},{-104,848.2,14.42}},
 {{-120,847.,.08},{-94,858.8,11.95}}};
extern "C" int drawH(int k,B*buf,int sam){
 const Cam&c=cams[k];const Cam&prev=cams[k-1];float footprint=1.f/c.f;
 int changed=0;
 // Primary ray budget follows the projected mesh, including near-plane cuts.
 constexpr int dim=W/8;
 static unsigned char region[H/8][dim];
 std::fill(&region[0][0],&region[0][0]+H*W/64,(B)0);
 for(int id=0;id<nt;id++){
  Tri&t=fg[id];V a=c.proj(t.a.p),b=c.proj(t.b.p),e=c.proj(t.c.p);
  if(max({a.z,b.z,e.z})<.001f)continue;
  int y0=max(0,(int)((min({a.y,b.y,e.y})-1)/8)),y1=min(H/8,(int)((max({a.y,b.y,e.y})+1)/8)+1);
  int x0=max(0,(int)((min({a.x,b.x,e.x})-1)/8)),x1=min(dim,(int)((max({a.x,b.x,e.x})+1)/8)+1);
  if(y0>=y1||x0>=x1)continue;
  B val=t.a.m==21?1:sam;
  for(int j=y0;j<y1;j++){
   B *row=region[j];
   for(int i=x0;i<x1;i++)row[i]=max(row[i],val);
  }
 }

 static int pL[H]={},pR[H]={};
 #pragma omp parallel for schedule(dynamic,8) reduction(+:changed)
 for(int y=0;y<H;y++){
  int row=y*W;int l=W,r=0;
  if(pL[y]<pR[y])fill(ink+row+pL[y],ink+row+pR[y],Ink{});
  // Conservative scanline interval of the clipped object. Thin leaves receive
  // the same sample positions on every frame, even when far from the lens.
  V start=ray(c,.5f,y+.5f),step=c.r*footprint;
  for(int x=0;x<W;x+=8){
   int samples=region[y/8][x/8];if(!samples)continue;
   V d=start+step*(x+3.5f);
   V inv={1.f/d.x,1.f/d.y,1.f/d.z};bool ok=false;
   float extent=c.p.y<725?1.77f:(c.p.y<770?.74f:.42f);
   V over={extent,extent,extent};
   for(const auto&box:vols)if(overlap(box.a-over,box.b+over,c.p,inv,415)){ok=true;break;}
   if(!ok)continue;
   for(int i=x;i<x+8;i++){
    int o=row+i;
    V dir=start+step*i;
    float z=500;
    Ink u{};
    for(int t=0;t<samples;t++){
     const float jx[4]={-.342f,.342f,-.155f,.155f},jy[4]={-.155f,.155f,.342f,-.342f};
     V d0=samples<2?dir:dir+(c.r*jx[t]+c.u*jy[t])*footprint;
     float z0=500;
     Ink v=trace(c.p,d0,footprint,z0);z=min(z,z0);u=u+v;
    }
    if(u.a>0){
     ink[o]=u*(1.f/samples);Z[o]=z;
     l=min(l,i);r=max(r,i+1);changed++;
    }
   }
  }
  pL[y]=l;pR[y]=r;
 }
 if(!changed)return 0;
 // Reconstruct motion over a 0.54 shutter directly from the two poses.
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j+=2){
  int lo=max(0,min(pL[j],pL[j+1])-2),hi=min(W,max(pR[j],pR[j+1])+2);
  for(int i=lo&~1;i<hi;i+=2){
   int pos=j*W+i;
   float z=500;
   for(int a:{0,1,W,W+1})if(ink[pos+a].a>.001f)z=min(z,Z[pos+a]);
   if(z>=489)continue;
   V p=c.p+ray(c,i+1.f,j+1.f)*z; V b=prev.proj(p);
   float dx=i+1-b.x,dy=j+1-b.y;
   float vel=sqrtf(dx*dx+dy*dy);
   float nearText=smooth((2.62f-abs(p.y-858.49f))*.62f)*smooth((4.25f-abs(p.z-8.81f))*.42f)*smooth((10.5f-abs(p.x+105.1f))*.25f);
   float r=(.282f-.115f*nearText)*min(1.f,114/max(1.f,vel));dx*=r;dy*=r;
   int ns=clamp(int(vel*r*.83f)+1,2,15);
   float mul=1.f/(2*ns+1);
   float alpha=0.f,green=0,red=0;
   for(int h=0;h<4;h++){
    int x=i+(h&1),y=j+(h>>1);Ink sample={};
    for(int s=-ns;s<=ns;s++){
     float t=s*(1.f/ns),q=.274f*((s%2==0)?1.f:-1.f);
     sample=sample+tap(x+t*dx+q,y+t*dy+.225f*((s%3)-.1f));
    }
    auto &v=buf[x+y*W];
    v=enc(v+mul*(sample.y-v*sample.a));
    alpha+=sample.a*mul;green+=sample.u*mul;red+=sample.v*mul;
   }
   int cc=F+(j>>1)*U+(i>>1);
   auto&u=buf[cc],&v=buf[cc+F/4];
   u=enc(u+(green-alpha*u)*.25f);v=enc(v+(red-alpha*v)*.25f);
  }
 }
 return changed;
}
