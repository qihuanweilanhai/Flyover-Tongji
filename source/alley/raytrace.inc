extern "C" void probe(V *start,V *end,int n,int *ids,int *out,float *z){
 for(int i=0;i<n;i++){
  const auto q=start[i],d=end[i]-q;
  RTCRayHit h{},g{};
  int id=sceneHit(q,d,.000006f,1.f,h,true);
  int result=-1;
  float depth=1;
  if(id>=0)result=ids[id],depth=h.ray.tfar;
  if(hit(detail,q,d,.000006f,depth,g)){
   result=-g.hit.primID-2,depth=g.ray.tfar;
  }
  out[i]=result;z[i]=depth;
 }
}
