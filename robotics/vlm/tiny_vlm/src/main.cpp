#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
namespace fs=std::filesystem;
using Vec=std::vector<double>; using Mat=std::vector<Vec>;
constexpr int D=32,V=12;
const std::vector<std::string> vocab{"<bos>","<eos>","color","shape","position","red","green","blue","square","cross","left","right"};
struct Example{int question,answer;Vec pixels;};
std::vector<Example> read_data(const fs::path& path){
 std::ifstream in(path);if(!in)throw std::runtime_error("Run make dataset first");
 std::vector<Example> rows;int q,a;
 while(in>>q){if(!(in>>a)||q<2||q>4||a<5||a>=V)throw std::runtime_error("Invalid dataset IDs");Vec pixels(192);for(auto& p:pixels){int v;if(!(in>>v)||v<0||v>255)throw std::runtime_error("Invalid pixel");p=v/255.;}rows.push_back({q,a,pixels});}
 if(!in.eof()||rows.empty())throw std::runtime_error("Invalid or empty dataset");
 return rows;
}
struct Model{
 std::map<std::string,Vec> w;bool trained;
 explicit Model(const fs::path& path){
  std::ifstream in(path);std::string magic,name;int stage;size_t count;
  if(!(in>>magic>>stage)||magic!="TINY_VLM_V1"||(stage!=0&&stage!=1))throw std::runtime_error("Invalid weights; run make generate");
  trained=stage;
  std::map<std::string,size_t> expected{{"position",7*D},{"embedding.weight",V*D}};
  auto expect=[&](const std::string& n,int i,int o){expected[n+".weight"]=i*o;expected[n+".bias"]=o;};
  expect("vision",48,16);expect("projector",16,D);expect("global_vision",4*D,D);for(auto n:{"q","k","v","out","ff"})expect(n,D,D);expect("head",D,V);
  while(in>>name){if(!(in>>count)||!expected.count(name)||expected.at(name)!=count||w.count(name))throw std::runtime_error("Unexpected tensor: "+name);Vec values(count);for(auto& x:values)if(!(in>>x)||!std::isfinite(x))throw std::runtime_error("Invalid tensor values");w.emplace(name,std::move(values));}
  if(w.size()!=expected.size())throw std::runtime_error("Missing tensors");
 }
 Vec linear(const std::string& name,const Vec& x)const{const auto& weight=w.at(name+".weight");Vec y=w.at(name+".bias");for(size_t j=0;j<y.size();++j)for(size_t i=0;i<x.size();++i)y[j]+=weight[j*x.size()+i]*x[i];return y;}
 Vec forward(const Example& e,const std::vector<int>& prefix)const{
  Mat x;
  for(int py=0;py<2;++py)for(int px=0;px<2;++px){Vec patch;for(int y=0;y<4;++y)for(int col=0;col<4;++col)for(int c=0;c<3;++c)patch.push_back(e.pixels[((py*4+y)*8+px*4+col)*3+c]);auto h=linear("vision",patch);for(auto& v:h)v=std::tanh(v);x.push_back(linear("projector",h));}
  auto add_token=[&](int id){const auto& emb=w.at("embedding.weight");x.emplace_back(emb.begin()+id*D,emb.begin()+(id+1)*D);};Vec flat;for(const auto& patch:x)flat.insert(flat.end(),patch.begin(),patch.end());auto global=linear("global_vision",flat);
  add_token(e.question);for(int id:prefix){add_token(id);for(int i=0;i<D;++i)x.back()[i]+=x[4][i]+global[i];}
  for(size_t t=0;t<x.size();++t)for(int i=0;i<D;++i)x[t][i]+=w.at("position")[t*D+i];
  // Last causal query attends to all available preceding tokens, including itself.
  Vec query=linear("q",x.back()),scores;Mat values;
  for(const auto& token:x){auto key=linear("k",token);double s=0;for(int i=0;i<D;++i)s+=query[i]*key[i];scores.push_back(s/std::sqrt(D));values.push_back(linear("v",token));}
  double max=*std::max_element(scores.begin(),scores.end()),sum=0;for(auto& s:scores){s=std::exp(s-max);sum+=s;}
  Vec context(D,0);for(size_t t=0;t<values.size();++t)for(int i=0;i<D;++i)context[i]+=scores[t]/sum*values[t][i];
  auto h=linear("out",context);for(int i=0;i<D;++i)h[i]+=x.back()[i];auto ff=linear("ff",h);for(int i=0;i<D;++i)h[i]+=std::tanh(ff[i]);return linear("head",h);
 }
};
int argmax(const Vec& x){return int(std::max_element(x.begin(),x.end())-x.begin());}
std::string env(const char* key){const char* x=std::getenv(key);return x?x:"";}
void emit(const char* label,const Vec& v){std::cout<<label;for(double x:v)std::cout<<' '<<std::setprecision(9)<<x;std::cout<<'\n';}
int main(int argc,char** argv){try{
 if(argc<2||argc>3)throw std::runtime_error("usage: tiny_vlm_demo model.txt [--eval]");
 fs::path path=argv[1];Model m(path);auto data=read_data(path.parent_path().parent_path()/"dataset/test.txt");
 if(argc==3){if(std::string(argv[2])!="--eval")throw std::runtime_error("Unknown argument");if(!m.trained)throw std::runtime_error("Run make train before evaluation");for(const auto& e:data){int a=argmax(m.forward(e,{0}));int b=argmax(m.forward(e,{0,a}));std::cout<<a<<' '<<b<<'\n';}return 0;}
 auto s=env("SAMPLE");size_t n=s.empty()?0:std::stoul(s);if(n>=data.size())throw std::runtime_error("SAMPLE out of range");auto e=data[n];auto prompt=env("PROMPT");
 if(!prompt.empty()){auto i=std::find(vocab.begin()+2,vocab.begin()+5,prompt);if(i==vocab.begin()+5)throw std::runtime_error("PROMPT must be color, shape or position");e.question=int(i-vocab.begin());}
 auto first=m.forward(e,{0});int a=argmax(first);auto second=m.forward(e,{0,a});int b=argmax(second);std::cout<<"Trained: "<<(m.trained?"True":"False")<<"\nImage: (1, 8, 8, 3) Question: "<<vocab[e.question]<<"\nAnswer: "<<vocab[a]<<' '<<vocab[b]<<'\n';emit("logits1:",first);emit("logits2:",second);return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
