// Material excerpts from the Bridge Hall and Wind Engineering Hall courtyard.
// Requires the original renderer types, textures, light tables and ray tracer.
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
