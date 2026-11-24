#include <functional>
#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class ActionListener : public rclcpp::Node {
 public:
  ActionListener() : Node("vla_action_listener") {
    sub_ = create_subscription<std_msgs::msg::String>(
      "/vla/action", 10,
      [this](std_msgs::msg::String::SharedPtr msg) {
        RCLCPP_INFO(get_logger(), "VLA command (inspect and validate before use): %s", msg->data.c_str());
      });
  }
 private:
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
};
int main(int argc, char **argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<ActionListener>());
  rclcpp::shutdown();
  return 0;
}
