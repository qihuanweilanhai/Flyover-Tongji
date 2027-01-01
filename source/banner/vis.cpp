#include <embree4/rtcore.h>
#include <cmath>
#include <algorithm>
struct V {float x,y,z;};
struct Id {unsigned a,b,c;};
extern "C" void visible(V *geo,int n,int nc,int nrows,int ncols,V*eye,V*target,unsigned char* out) {
 auto dev=rtcNewDevice("threads=3");auto s=rtcNewScene(dev);auto g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,geo,0,sizeof(V),n*3);
 auto*ind=(Id*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,sizeof(Id),n);
 for(unsigned i=0;i<n;i++)ind[i]={3*i,3*i+1,3*i+2};
 rtcCommitGeometry(g);rtcAttachGeometry(s,g);rtcReleaseGeometry(g);rtcCommitScene(s);
 #pragma omp parallel for schedule(dynamic,1) num_threads(3)
 for(int k=0;k<nc;k++){
   V e=eye[k],t=target[k];
   for(int j=0;j<nrows;j++)for(int i=0;i<ncols;i++){
      V a={t.x+.012f*(i-(ncols-1)*.5f),t.y,4.104f-.012f*j};
      RTCRay r={};r.org_x=e.x;r.org_y=e.y;r.org_z=e.z;
      r.dir_x=a.x-e.x;r.dir_y=a.y-e.y;r.dir_z=a.z-e.z;
      r.tnear=.00002f;r.tfar=.99998f;r.mask=~0u;
      rtcOccluded1(s,&r);out[(k*nrows+j)*ncols+i]=r.tfar>0?255:0;
   }
 }
 rtcReleaseScene(s);rtcReleaseDevice(dev);
}
