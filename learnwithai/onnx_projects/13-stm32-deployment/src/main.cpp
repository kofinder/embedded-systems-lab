#include "lab.hpp"
#include <cerrno>
#include <chrono>
#include <cstring>
#include <fcntl.h>
#include <termios.h>
#include <thread>
#include <unistd.h>
#include <poll.h>
class Serial {
    int fd_=-1;
public:
    explicit Serial(const char* device){
        fd_=open(device,O_RDWR|O_NOCTTY|O_CLOEXEC|O_NONBLOCK);
        if(fd_<0)throw std::runtime_error(std::string("Open serial: ")+std::strerror(errno));
        termios t{};
        if(tcgetattr(fd_,&t)!=0){close(fd_);throw std::runtime_error("tcgetattr failed");}
        cfmakeraw(&t);cfsetispeed(&t,B115200);cfsetospeed(&t,B115200);
        t.c_cflag=(t.c_cflag & ~(CSIZE|PARENB|CSTOPB|CRTSCTS))|CS8|CLOCAL|CREAD;
        t.c_cc[VMIN]=0;t.c_cc[VTIME]=0;
        if(tcsetattr(fd_,TCSANOW,&t)!=0){close(fd_);throw std::runtime_error("tcsetattr failed");}
        tcflush(fd_,TCIOFLUSH);
    }
    Serial(const Serial&)=delete;Serial& operator=(const Serial&)=delete;
    ~Serial(){if(fd_>=0)close(fd_);}
    void command(char c){
        // Wait for output readiness with a finite timeout. One-byte protocol.
        pollfd p{fd_,POLLOUT,0};
        lab::require(poll(&p,1,250)>0 && (p.revents&POLLOUT),"Serial output timeout");
        lab::require(write(fd_,&c,1)==1,"Serial write failed");
    }
};
char decide(float score){lab::require(std::isfinite(score),"Bad score");return score>0?'1':'0';}
int main(int argc,char** argv) try {
    lab::Model m("models/led_score.onnx");
    if(argc==1 || (argc==2&&std::string(argv[1])=="--dry-run")){
        for(float x:{0.f,.25f,.75f,1.f}){std::vector<float> in{x};float score=m.run(in,{1}).data.at(0);char c=decide(score);
            lab::require(c==(x>.5f?'1':'0'),"Unexpected command");std::cout<<x<<" -> "<<score<<" -> LED "<<c<<'\n';}
        std::cout<<"PASS: dry run; no serial opened\n";return 0;
    }
    lab::require(argc==4&&std::string(argv[1])=="--serial","Usage: led_host --dry-run | --serial DEVICE INPUT_0_TO_1");
    float x=std::stof(argv[3]);lab::require(std::isfinite(x)&&x>=0&&x<=1,"Input outside [0,1]");
    std::vector<float> in{x};char cmd=decide(m.run(in,{1}).data.at(0));
    Serial port(argv[2]);port.command('0'); // default safe state
    // Bounded LED-only demonstration. Repeated messages refresh MCU timeout.
    for(int i=0;i<20;++i){port.command(cmd);std::this_thread::sleep_for(std::chrono::milliseconds(100));}
    port.command('0');std::cout<<"LED command "<<cmd<<" sent for 2 seconds; OFF sent. Check board visually.\n";
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
