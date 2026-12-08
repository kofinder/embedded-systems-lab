#include "lab.hpp"
#include <opencv2/opencv.hpp>
#include <opencv2/dnn.hpp>
#include <map>
struct Detection {cv::Rect box;float score;int cls;};
std::vector<Detection> detect(lab::Model& m,const cv::Mat& img,int classes){
    constexpr int S=640;float scale=std::min(S/static_cast<float>(img.cols),S/static_cast<float>(img.rows));
    int w=std::max(1,static_cast<int>(std::round(img.cols*scale))),h=std::max(1,static_cast<int>(std::round(img.rows*scale)));
    int dx=(S-w)/2,dy=(S-h)/2;cv::Mat padded(S,S,CV_8UC3,cv::Scalar(114,114,114));
    cv::Mat resized;cv::resize(img,resized,{w,h});resized.copyTo(padded(cv::Rect(dx,dy,w,h)));
    // BGR -> RGB, [0,1], planar NCHW.
    cv::Mat blob=cv::dnn::blobFromImage(padded,1.0/255.0,{S,S},cv::Scalar(),true,false,CV_32F);
    lab::require(blob.isContinuous(),"Expected contiguous input");
    std::vector<float> input(blob.ptr<float>(),blob.ptr<float>()+blob.total());
    auto r=m.run(input,{1,3,S,S});const int64_t F=4+classes;
    lab::require(r.shape.size()==3 && r.shape[0]==1,"Expected rank-3 YOLOv8 output");
    bool channel_first=r.shape[1]==F;
    lab::require(channel_first || r.shape[2]==F,"Unsupported detector output (need raw YOLOv8, no NMS)");
    int64_t N=channel_first?r.shape[2]:r.shape[1];
    auto at=[&](int64_t n,int64_t f){return r.data.at(static_cast<size_t>(channel_first?f*N+n:n*F+f));};
    std::map<int,std::vector<Detection>> groups;
    for(int64_t n=0;n<N;++n){
        int cls=-1;float score=0.25f;
        for(int c=0;c<classes;++c){float s=at(n,4+c);if(std::isfinite(s)&&s>score){score=s;cls=c;}}
        if(cls<0)continue;
        float cx=at(n,0),cy=at(n,1),bw=at(n,2),bh=at(n,3);
        if(!std::isfinite(cx)||!std::isfinite(cy)||!std::isfinite(bw)||!std::isfinite(bh)||bw<=0||bh<=0)continue;
        float sx=static_cast<float>(w)/img.cols, sy=static_cast<float>(h)/img.rows;
        auto clipx=[&](float p){return static_cast<int>(std::clamp((p-dx)/sx,0.f,static_cast<float>(img.cols)));};
        auto clipy=[&](float p){return static_cast<int>(std::clamp((p-dy)/sy,0.f,static_cast<float>(img.rows)));};
        int x1=clipx(cx-bw/2),y1=clipy(cy-bh/2),x2=clipx(cx+bw/2),y2=clipy(cy+bh/2);
        if(x2>x1&&y2>y1)groups[cls].push_back({cv::Rect(x1,y1,x2-x1,y2-y1),score,cls});
    }
    std::vector<Detection> found;
    for(auto& kv:groups){std::vector<cv::Rect> boxes;std::vector<float> scores;std::vector<int> keep;
        for(const auto& d:kv.second){boxes.push_back(d.box);scores.push_back(d.score);}
        cv::dnn::NMSBoxes(boxes,scores,.25f,.45f,keep);
        for(int i:keep)found.push_back(kv.second.at(i));}
    return found;
}
void annotate(cv::Mat& frame,const std::vector<Detection>& ds){
    for(const auto& d:ds){cv::rectangle(frame,d.box,{0,255,0},2);cv::putText(frame,"class "+std::to_string(d.cls)+" "+cv::format("%.2f",d.score),
        {d.box.x,std::max(15,d.box.y-4)},cv::FONT_HERSHEY_SIMPLEX,.5,{0,255,0},1);}
}
int main(int argc,char** argv) try {
    std::string mode=argc>1?argv[1]:"fixture";
    if(mode=="fixture"){
        lab::Model m("models/fixture.onnx");cv::Mat red(640,640,CV_8UC3,cv::Scalar(0,0,255));
        auto ds=detect(m,red,1);lab::require(ds.size()==1,"NMS fixture expected one box");
        cv::Mat black(640,640,CV_8UC3,cv::Scalar(0,0,0));lab::require(detect(m,black,1).empty(),"Black fixture must not detect");
        annotate(red,ds);lab::require(cv::imwrite("fixture_output.png",red),"Image write failed");
        std::cout<<"PASS: synthetic fixture (not a trained detector); fixture_output.png\n";return 0;
    }
    lab::require(argc==4 && (mode=="image"||mode=="camera"),"Usage: detect fixture | image MODEL IMAGE | camera MODEL INDEX");
    lab::Model m(argv[2]);
    if(mode=="image"){
        cv::Mat img=cv::imread(argv[3]);lab::require(!img.empty(),"Cannot read image");auto ds=detect(m,img,80);annotate(img,ds);
        lab::require(cv::imwrite("detections.png",img),"Image write failed");std::cout<<ds.size()<<" detections; detections.png\n";
    }else{
        cv::VideoCapture cap(std::stoi(argv[3]));lab::require(cap.isOpened(),"Cannot open camera");
        cv::Mat img;while(cap.read(img)&&!img.empty()){annotate(img,detect(m,img,80));cv::imshow("ONNX detector",img);int k=cv::waitKey(1);if(k==27||k=='q')break;}
    }return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
