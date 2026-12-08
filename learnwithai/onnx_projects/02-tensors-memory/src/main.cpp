#include "lab.hpp"
#include <array>
int main(int argc,char** argv) try {
    lab::Model model(argc>1?argv[1]:"models/tensor.onnx");
    std::vector<float> x{1,2,3,4,5,6};
    const std::vector<int64_t> shape{2,3};
    std::cout<<"Model shape ";lab::shape_print(model.input_shape());
    std::cout<<"\nConcrete shape ";lab::shape_print(shape);
    std::cout<<"\nFP32 bytes: "<<x.size()*sizeof(float)<<'\n';
    for(size_t row=0;row<2;++row)for(size_t col=0;col<3;++col){
        auto index=row*3+col;
        std::cout<<"["<<row<<","<<col<<"] offset="<<index*sizeof(float)
                 <<" address="<<static_cast<const void*>(x.data()+index)<<'\n';
    }
    auto r=model.run(x,shape);
    const std::vector<float> expected{11,22,33,14,25,36};
    lab::require(r.shape==shape,"Unexpected output shape");
    for(size_t i=0;i<expected.size();++i){lab::near(r.data.at(i),expected[i]);std::cout<<r.data[i]<<' ';}
    std::cout<<'\n';
    std::vector<float> batch3(9,1); auto r3=model.run(batch3,{3,3});
    lab::require(r3.data.size()==9,"Dynamic batch failed");
    bool rejected=false;try{model.run(x,{2,4});}catch(const std::runtime_error&){rejected=true;}
    lab::require(rejected,"Invalid shape should fail");
    // Allocate an owned int64 tensor separately (not fed to this FP32 model).
    Ort::AllocatorWithDefaultOptions allocator;
    const std::array<int64_t,1> dims{3};
    auto ids=Ort::Value::CreateTensor<int64_t>(allocator,dims.data(),dims.size());
    auto p=ids.GetTensorMutableData<int64_t>();p[0]=7;p[1]=8;p[2]=9;
    lab::require(ids.GetTensorData<int64_t>()[2]==9,"Owned tensor error");
    std::cout<<"INT64 bytes: "<<3*sizeof(int64_t)<<"\nPASS\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
