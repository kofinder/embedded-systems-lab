#include <iostream>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/image.hpp>
#include <std_msgs/msg/float32_multi_array.hpp>
#include "engine.hpp"
#include <chrono>
class Inference : public rclcpp::Node {
 std::unique_ptr<Engine> engine;
 rclcpp::Publisher<std_msgs::msg::Float32MultiArray>::SharedPtr pub;
 rclcpp::Subscription<sensor_msgs::msg::Image>::SharedPtr sub;
 public: Inference():Node("onnx_cpp"){
 auto path=declare_parameter<std::string>("model_path", "");if(path.empty())throw std::runtime_error("model_path required");engine=std::make_unique<Engine>(path);
 pub=create_publisher<std_msgs::msg::Float32MultiArray>("/perception/cpp/rgb_mean",10);
 sub=create_subscription<sensor_msgs::msg::Image>("/camera/image_raw",rclcpp::SensorDataQoS(),[this](sensor_msgs::msg::Image::ConstSharedPtr m){try{auto x=preprocess(m->data,m->height,m->width,m->step,m->encoding);auto t=std::chrono::steady_clock::now();auto y=engine->run(x);auto ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count();std_msgs::msg::Float32MultiArray out;out.data.assign(y.begin(),y.end());pub->publish(out);RCLCPP_DEBUG(get_logger(),"inference and validation: %.3f ms",ms);}catch(const std::exception& e){RCLCPP_ERROR(get_logger(),"%s",e.what());}});
 }};
int main(int argc,char** argv){rclcpp::init(argc,argv);try{rclcpp::spin(std::make_shared<Inference>());}catch(const std::exception& e){std::cerr<<e.what()<<'\n';rclcpp::shutdown();return 1;}rclcpp::shutdown();return 0;}
