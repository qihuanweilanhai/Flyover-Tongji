#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
using B=unsigned char;constexpr int W=3840,H=2160;
float clamp01(float x){return min(1.f,max(.0f,x));}
float smooth(float x){float t=clamp01(x);return t*t*(3.f-2.f*t);}
int pack(float y){return int(y+.5f);}
float sample(B* m,int w,int h,float x,float y){
 if(x<0||y<0||x>=w-1||y>=h-1)return .0f;
 int i=int(x),j=int(y);x-=i;y-=j;m+=i+j*w;
 return ((m[0]*(1-x)+m[1]*x)*(1-y)+(m[w]*(1-x)+m[w+1]*x)*y)/255.f;
}
extern "C" void apply_one(B *buf,B *mask,B *seal,int n,float*inv,float*light,int x0,int y0,int x1,int y1,float du,float dv,float a,float radius,int col){
 float alpha=smooth((radius-4.f)/8.f)*a;
 if(alpha<.001)return;
 B* cb=buf+H*W;B* cr=cb+W*H/4;
 float u0=col?138.6f:128.3f,v0=col?123.15f:137.8f;
 float bc=smooth((radius-14.f)/38.f);
 for(int j=y0;j<y1;j+=2) for(int i=x0;i<x1;i+=2){
   int t=j/2*(W/2)+i/2;
   float u=cb[t],v=cr[t];
   if(u<116||u>150||v>151||v<117)continue;
   float U=0,V=0;
   for(int g=0;g<2;g++)for(int h=0;h<2;h++){
      float p=i+h+.5f,q=j+g+.5f;
      float div=1.f/(inv[6]*p+inv[7]*q+inv[8]);
      float x=(inv[0]*p+inv[1]*q+inv[2])*div,z=(inv[3]*p+inv[4]*q+inv[5])*div;
      if(fabs(x)>.337||z<2.77||z>4.088)continue;
      float cov=sample(mask,55,112,27.f+x*(1/.012f),(4.104f-z)*(1/.012f));
      if(cov<=.0001f)continue;
      B &pixel=buf[(j+g)*W+i+h];
      float old=pixel;
      if(old>126)continue;
      float edge=smooth((.326f-fabs(x))/.063f)*smooth((4.078f-z)/.079f)*smooth((z-2.785f)/.089f);
      // Keep the woven material outside the actual letters, seal and their old motion trails.
      if(z<3.42f)edge*=smooth((.30f-fabs(x))/.084f);
      float A=cov*edge*alpha*smooth((126-old)/18.f);
      if(A<.003f)continue;
      float level=clamp((4.104f-z)/.012f,0.f,110.99f);
      int b=level;
      float base=light[b]+(level-b)*(light[b+1]-light[b]);
      float em=0;
      if(z>3.315f&&z<4.01f){
       float sx=n*(x/.548f+.5f)-.5f,sy=n*((3.672f-z)/.548f+.5f)-.5f;
       float dx=n*du/.548f,dy=n*dv/.548f;
       for(int l=-3;l<=3;l++)em+=sample(seal,n,n,sx+l*dx,sy+l*dy)*(4-abs(l));
       em*=.0625f;
      }
      float bg=base+clamp((old-base)*.48f,-6.f,2.5f);
      float ink=59.f+bc*9.f;
      float lum=bg+em*ink;
      pixel=pack(old+(lum-old)*A);
      U+=(u0+(136.f-u0)*em-u)*A;
      V+=(v0+(127.f-v0)*em-v)*A;
   }
   cb[t]=pack(u+.25f*U);cr[t]=pack(v+.25f*V);
 }
}
