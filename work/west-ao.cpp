#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;
struct Point{float x,y,z;};
extern "C" void calc_ao(int n,Point* verts,int nt, int *ix,float *sum, int samples) {
    int res=2048;
    vector<Point> v(n);
    vector<float> buffer(res*res);
    for(int s=0;s<samples;s++){
        float a=s*2.39996323,b=asin(.075+.9*(s+.5)/samples);
        float sa=sin(a),ca=cos(a),sb=sin(b),cb=cos(b);
        for (int i=0;i<n;i++) {
            auto q=verts[i];
            float t=q.x*sa+q.z*ca;
            v[i]=Point{(q.x*ca-q.z*sa)*6.15f+1024,((q.y-8)*cb-t*sb)*6.15f+1024,t*cb+(q.y-8)*sb};
        }
        fill(buffer.begin(),buffer.end(),-999.f);
        for(int i=0;i<nt;i++) {
            Point A=v[ix[i*3]],B=v[ix[i*3+1]],C=v[ix[i*3+2]];
            int l=max(0,(int)min({A.x,B.x,C.x})),r=min(res-1,(int)max({A.x,B.x,C.x}));
            int m=max(0,(int)min({A.y,B.y,C.y})),p=min(res-1,(int)max({A.y,B.y,C.y}));
            float dx=B.x-A.x,dy=B.y-A.y,ex=C.x-A.x,ey=C.y-A.y;
            float det=dx*ey-dy*ex;
            if(abs(det)<.02)continue;
            dx/=det;dy/=det;ex/=det;ey/=det;
            for(int y=m;y<=p;y++)for(int x=l;x<=r;x++) {
                float u=(x+.5f-A.x)*ey-(y+.5f-A.y)*ex;
                float t=(y+.5f-A.y)*dx-(x+.5f-A.x)*dy;
                if(u>=0&&t>=0&&u+t<=1){
                    float z=A.z+u*(B.z-A.z)+t*(C.z-A.z);
                    auto& f=buffer[y*res+x]; if(z>f)f=z;
                }
            }
        }
        for(int i=0;i<n;i++) {
            auto q=v[i];
            int x=q.x,y=q.y;
            if(x<0||x>=res||y<0||y>=res)continue;
            float d=buffer[x+y*res]-q.z;
            if(d>.225f) sum[i]+=1.f/(1.f+d*.062f)/samples;
        }
    }
}
