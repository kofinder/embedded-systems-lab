#include "lab.hpp"
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/float32.hpp>
#include <memory>
class Inference: public rclcpp::Node {
    std::unique_ptr<lab::Model> model_;
    rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr pub_;
    rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr sub_;
public:
    Inference():Node("onnx_inference"){
        auto path=declare_parameter<std::string>("model_path","");
        lab::require(!path.empty(),"Pass -p model_path:=/absolute/path/to/model.onnx");
        model_=std::make_unique<lab::Model>(path);
        pub_=create_publisher<std_msgs::msg::Float32>("/onnx_demo/prediction",10);
        sub_=create_subscription<std_msgs::msg::Float32>("/onnx_demo/input",10,
            [this](std_msgs::msg::Float32::ConstSharedPtr msg){
                try{
                    lab::require(std::isfinite(msg->data),"Nonfinite observation");
                    std::vector<float> x{msg->data};auto result=model_->run(x,{1});
                    std_msgs::msg::Float32 y;y.data=result.data.at(0);
                    lab::require(std::isfinite(y.data),"Nonfinite output");pub_->publish(y);
                    RCLCPP_INFO(get_logger(),"input=%.3f prediction=%.3f",static_cast<double>(msg->data),static_cast<double>(y.data));
                }catch(const std::exception& e){RCLCPP_ERROR(get_logger(),"Inference rejected: %s",e.what());}
            });
        RCLCPP_INFO(get_logger(),"Ready; educational prediction topic only");
    }
};
int main(int argc,char** argv){rclcpp::init(argc,argv);int code=0;
    try{rclcpp::spin(std::make_shared<Inference>());}catch(const std::exception& e){std::cerr<<e.what()<<'\n';code=1;}
    rclcpp::shutdown();return code;
}
