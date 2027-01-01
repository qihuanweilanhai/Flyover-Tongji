#include "courtyard.cpp"
static int sweep(V p,V d,float end,float &r){
 RTCRayHit h{}; float t=.012;
 for(int i=0;i<22;i++){
  if(!hit(detail,p,d,t,end,h))return -1;
  int id=h.hit.primID;
  if(surfaces[id].mat==54){
   const auto&q=obj[id];
   float a=h.hit.u,b=h.hit.v,c=1-a-b;
   float u=q.a.u*c+q.b.u*a+q.c.u*b,v=q.a.v*c+q.b.v*a+q.c.v*b;
   if(maps[u>1.5f].sample(u,v)<118){t=h.ray.tfar+.00024f;continue;}
  }
  r=h.ray.tfar;return id;
 }return -1;
}
static inline V view(V p,V d,V sun,float rnd,int k){
 RTCRayHit h{};float z=75.f;
 int b=sceneHit(p,d,.01f,z,h,true);if(b!=-1)z=h.ray.tfar;
 int i=sweep(p,d,z,z);
 if(i<0&&b<0)return {113+19*tile(p.x+5*d.x,p.y+5*d.y),102,114};
 V o=p+d*z,N;
 if(i>=0)N=surfaces[i].normal;
 else N=V{h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z}.unit();
 if(N.dot(d)>0)N=N*(-1.);
 V off=o+N*.0045f;
 float dist;
 bool shadow=sweep(off,sun,80,dist)!=-1||sceneHit(off,sun,.008f,80,h)>=0;
 float key=shadow?.0f:1.f;
 V ycc;
 if(i>=0)ycc=shade(o,N,d,surfaces[i],sun,key,0,z);
 else {
  auto &q=bg[b];auto a=q.a.rgb;
  float y=.2126f*a.x+.7152f*a.y+.0722f*a.z;
  bool green=q.a.m==9||q.a.m==14||a.y>1.06*a.x;
  float n=tile(o.x*4.f,o.y*4.f)*8+tile(o.x*33.f,o.y*33.f)*11+tile(o.x*1.04,o.y*1.04)*7.f;
  float light=.66f+.13f*N.z+.52f*key*sat(N.dot(sun));
  ycc=green?V{21+(32.f+y*142.f+n)*light,111+3*rnd,116.f+rnd*3}:V{25+(32.f+y*169.f+n*.33f)*light,128.6f,129};
 }
 float angle=rnd*6.28318;
 float rho=sqrtf((k+.6f)/16.f);
 V dd=V{rho*cosf(angle),rho*sinf(angle),sqrtf(1-rho*rho)};
 V side=(abs(N.z)<.95f?V{0,0,1}:V{1,0,0}).cross(N).unit(),up=N.cross(side);
 dd=side*dd.x+up*dd.y+N*dd.z;
 dist=1.85f;int b1=sceneHit(off,dd,.014f,dist,h,true);
 if(b1!=-1)dist=h.ray.tfar;
 sweep(off,dd,dist,dist);
 ycc.x=16.f+(ycc.x-16.f)*(1.166f-.485f*expf(-dist*2.12f));
 return ycc;
}
extern "C" void inspectView(int frame,V*where,int w,int h,float f,int samples,B*rgb){
 V p=where[0],d=(where[1]-p).unit(),a=d.cross(V{0,0,1}).unit(),u=a.cross(d).unit();
 #pragma omp parallel for num_threads(2) schedule(dynamic,4)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  V T={};unsigned seed=(x+1)*174161u+(y+1)*36765883u;
  auto rnd=[&](){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return float(seed&65535)*.0000152587890625f;};
  for(int s=0;s<samples;s++){
   V ray=d+a*((x-.5f*w+(s%4+rnd())*.25f)/f)+u*((.5f*h-y-(s/4+rnd())*.25f)/f);
   V sun=(lights[frame]+V{rnd()-.5f,rnd()-.5f,rnd()-.5f}*.048f).unit();
   T=T+view(p,ray.unit(),sun,rnd(),s%16);
  }
  T=T*(1.f/samples);B*out=rgb+(w*y+x)*3;
  float l=(T.x-16)*1.164f,cb=T.y-128,cr=T.z-128;
  auto byte=[](float c){return int(max(0.f,min(255.f,c+.5f)));};
  out[2]=byte(l+1.793f*cr);out[1]=byte(l-.213f*cb-.533f*cr);out[0]=byte(l+2.112f*cb);
 }
}
