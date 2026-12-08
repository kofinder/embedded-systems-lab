#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>
#include <vector>
namespace seg {
constexpr int S=640,K=80,N=8400,M=32,P=160,D=4+K+M;
using Box=std::array<double,4>;
struct Geometry {int width,height; double sx,sy; int left,top;};
struct Detection {int cls; float score; Box box; int candidate;};
inline double iou(const Box& a,const Box& b){
    double inter=std::max(0.,std::min(a[2],b[2])-std::max(a[0],b[0]))*std::max(0.,std::min(a[3],b[3])-std::max(a[1],b[1]));
    double u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter;
    return u>0?inter/u:0.;
}
inline std::vector<Detection> nms(std::vector<Detection> items,double threshold=.45){
    std::sort(items.begin(),items.end(),[](const auto& a,const auto& b){return a.score==b.score?a.candidate<b.candidate:a.score>b.score;});
    std::vector<Detection> kept;
    for(const auto& d:items) if(std::none_of(kept.begin(),kept.end(),[&](const auto& k){return d.cls==k.cls&&iou(d.box,k.box)>threshold;})) kept.push_back(d);
    return kept;
}
inline std::vector<Detection> decode(const std::vector<float>& raw,const Geometry& g,double conf=.25,double overlap=.45,size_t max_det=300){
    if(raw.size()!=size_t(D*N)||!std::all_of(raw.begin(),raw.end(),[](float v){return std::isfinite(v);})) throw std::runtime_error("Invalid raw output");
    if(!(conf>=0&&conf<=1&&overlap>=0&&overlap<=1&&max_det>0)) throw std::runtime_error("Invalid thresholds");
    std::vector<Detection> items;
    for(int j=0;j<N;++j){int cls=0;float best=raw[4*N+j];
        for(int c=0;c<K;++c){float score=raw[(c+4)*N+j]; if(score< -1e-5f||score>1+1e-5f) throw std::runtime_error("Expected activated scores"); if(score>best){best=score;cls=c;}}
        if(best<conf) continue;
        double x=raw[j],y=raw[N+j],w=raw[2*N+j],h=raw[3*N+j];
        if(w>0&&h>0)items.push_back({cls,best,{x-w/2,y-h/2,x+w/2,y+h/2},j});
    }
    std::vector<Detection> result;
    for(auto d:nms(std::move(items),overlap)){
        d.box={std::clamp((d.box[0]-g.left)/g.sx,0.,double(g.width)),std::clamp((d.box[1]-g.top)/g.sy,0.,double(g.height)),std::clamp((d.box[2]-g.left)/g.sx,0.,double(g.width)),std::clamp((d.box[3]-g.top)/g.sy,0.,double(g.height))};
        if(d.box[2]>d.box[0]&&d.box[3]>d.box[1]){result.push_back(d);if(result.size()==max_det)break;}
    }
    return result;
}
inline void validate_proto(const std::vector<float>& p){
    if(p.size()!=size_t(M*P*P)||!std::all_of(p.begin(),p.end(),[](float v){return std::isfinite(v);}))throw std::runtime_error("Invalid prototypes");
}
inline std::vector<unsigned char> reconstruct(const std::vector<float>& raw,const std::vector<float>& p,const Detection& d,const Geometry& g){
    std::vector<double> logits(P*P,0.);
    for(int k=0;k<M;++k){double c=raw[(4+K+k)*N+d.candidate];for(int i=0;i<P*P;++i)logits[i]+=c*p[k*P*P+i];}
    std::vector<unsigned char> mask(size_t(g.width)*g.height,0);
    int l=std::max(0,int(std::ceil(d.box[0]-.5))),t=std::max(0,int(std::ceil(d.box[1]-.5)));
    int r=std::min(g.width,int(std::ceil(d.box[2]-.5))),b=std::min(g.height,int(std::ceil(d.box[3]-.5)));
    for(int y=t;y<b;++y){double py=std::clamp(((y+.5)*g.sy+g.top)*P/S-.5,0.,double(P-1));int iy=int(py),jy=std::min(iy+1,P-1);double fy=py-iy;
        for(int x=l;x<r;++x){double px=std::clamp(((x+.5)*g.sx+g.left)*P/S-.5,0.,double(P-1));int ix=int(px),jx=std::min(ix+1,P-1);double fx=px-ix;
            double a=logits[iy*P+ix]*(1-fx)+logits[iy*P+jx]*fx,z=logits[jy*P+ix]*(1-fx)+logits[jy*P+jx]*fx;
            if(a*(1-fy)+z*fy>0)mask[size_t(y)*g.width+x]=255;
        }
    }return mask;
}
}
