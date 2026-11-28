#pragma once
#include <simulator/simulator.hpp>
#include <cmath>
#include <algorithm>
#include <iomanip>
#include <iostream>
#include <locale>
#include <stdexcept>
#include <string>

namespace robotics::menagerie {
inline const char* name(const mjModel* m, mjtObj type, int id) {
    const char* s = mj_id2name(m, type, id);
    return s ? s : "(unnamed)";
}
inline void inspect(const mjModel* m) {
    std::cout << "MuJoCo " << mj_versionString() << " | nq=" << m->nq
              << " nv=" << m->nv << " nu=" << m->nu << " bodies=" << m->nbody
              << " sensors=" << m->nsensor << " keyframes=" << m->nkey
              << " dt=" << m->opt.timestep << '\n';
    std::cout << "\nJoints (type: free=0 ball=1 slide=2 hinge=3)\n";
    for (int j=0; j<m->njnt; ++j) {
        std::cout << j << ' ' << name(m,mjOBJ_JOINT,j) << " type=" << m->jnt_type[j]
                  << " qposadr=" << m->jnt_qposadr[j] << " dofadr=" << m->jnt_dofadr[j]
                  << " limited=" << int(m->jnt_limited[j]);
        if (m->jnt_limited[j]) std::cout << " range=[" << m->jnt_range[2*j] << ',' << m->jnt_range[2*j+1] << ']';
        std::cout << '\n';
    }
    std::cout << "\nActuators (raw transmission/gain/bias enums; ctrl is not always torque)\n";
    for (int a=0; a<m->nu; ++a) {
        std::cout << a << ' ' << name(m,mjOBJ_ACTUATOR,a) << " trn=" << m->actuator_trntype[a]
                  << " trnid=" << m->actuator_trnid[2*a] << ',' << m->actuator_trnid[2*a+1]
                  << " gear0=" << m->actuator_gear[6*a] << " gain=" << m->actuator_gaintype[a]
                  << " bias=" << m->actuator_biastype[a] << " dyn=" << m->actuator_dyntype[a]
                  << " limited=" << int(m->actuator_ctrllimited[a]);
        if (m->actuator_ctrllimited[a]) std::cout << " ctrlrange=[" << m->actuator_ctrlrange[2*a] << ',' << m->actuator_ctrlrange[2*a+1] << ']';
        std::cout << '\n';
    }
    std::cout << "\nSensors\n";
    for (int s=0; s<m->nsensor; ++s)
        std::cout << s << ' ' << name(m,mjOBJ_SENSOR,s) << " adr=" << m->sensor_adr[s] << " dim=" << m->sensor_dim[s] << '\n';
    std::cout << "\nKeyframes\n";
    for (int k=0;k<m->nkey;++k) std::cout << k << ' ' << name(m,mjOBJ_KEY,k) << '\n';
}
inline std::string signal(const mjModel* m, mjtObj type, int id, const char* prefix) {
    std::string s = name(m,type,id);
    for (char& c : s) if (!( (c>='a'&&c<='z') || (c>='A'&&c<='Z') || (c>='0'&&c<='9') || c=='_')) c='_';
    return std::string(prefix)+std::to_string(id)+"_"+s;
}
inline void header(const mjModel* m) {
    std::cout << "time,contacts";
    for (int j=0;j<m->njnt;++j) {
        int nq=(m->jnt_type[j]==mjJNT_FREE?7:m->jnt_type[j]==mjJNT_BALL?4:1);
        int nv=(m->jnt_type[j]==mjJNT_FREE?6:m->jnt_type[j]==mjJNT_BALL?3:1);
        for(int k=0;k<nq;++k) std::cout << ',' << signal(m,mjOBJ_JOINT,j,"q_") << '_' << k;
        for(int k=0;k<nv;++k) std::cout << ',' << signal(m,mjOBJ_JOINT,j,"v_") << '_' << k;
    }
    for (int a=0;a<m->nu;++a) std::cout << ',' << signal(m,mjOBJ_ACTUATOR,a,"ctrl_") << ',' << signal(m,mjOBJ_ACTUATOR,a,"force_");
    for (int s=0;s<m->nsensor;++s) for(int k=0;k<m->sensor_dim[s];++k) std::cout << ',' << signal(m,mjOBJ_SENSOR,s,"sensor_") << '_' << k;
    std::cout << '\n';
}
inline void sample(const mjModel* m,const mjData* d) {
    std::cout << d->time << ',' << d->ncon;
    for (int j=0;j<m->njnt;++j) {
        int nq=(m->jnt_type[j]==mjJNT_FREE?7:m->jnt_type[j]==mjJNT_BALL?4:1);
        int nv=(m->jnt_type[j]==mjJNT_FREE?6:m->jnt_type[j]==mjJNT_BALL?3:1);
        for(int k=0;k<nq;++k) std::cout << ',' << d->qpos[m->jnt_qposadr[j]+k];
        for(int k=0;k<nv;++k) std::cout << ',' << d->qvel[m->jnt_dofadr[j]+k];
    }
    for (int a=0;a<m->nu;++a) std::cout << ',' << d->ctrl[a] << ',' << d->actuator_force[a];
    for (int s=0;s<m->nsensor;++s) for(int k=0;k<m->sensor_dim[s];++k) std::cout << ',' << d->sensordata[m->sensor_adr[s]+k];
    std::cout << '\n';
}
inline int run(int argc,char** argv) {
    if(argc<2) throw std::runtime_error("Usage: robot_sim model.xml [inspect|passive|keyframe]");
    simulator::Simulator sim(argv[1]);
    const auto* m=sim.m; auto* d=sim.d;
    std::string mode=argc>2?argv[2]:"passive";
    if(mode=="inspect") { inspect(m); return 0; }
    if(mode=="keyframe") {
        if(m->nkey==0) throw std::runtime_error("Model has no keyframe; use MODE=passive");
        mj_resetDataKeyframe(m,d,0);
        // Keyframe may contain a nonzero timestamp. Reset clock for comparable logs.
        d->time=0;
    } else if(mode!="passive") throw std::runtime_error("No controller implemented for this robot; use passive/keyframe or implement a robot-specific policy");
    const double dt=m->opt.timestep;
    if(!std::isfinite(dt)||dt<=0||dt<1e-6||dt>1.0) throw std::runtime_error("Unsupported timestep for starter");
    const int steps=static_cast<int>(std::ceil(2.0/dt));
    const int stride=std::max(1,static_cast<int>(std::round(0.01/dt)));
    std::cerr << "Baseline simulation, mode=" << mode << "; no custom feedback controller\n";
    std::cout.imbue(std::locale::classic()); std::cout << std::fixed << std::setprecision(12);
    header(m);
    for(int i=0;i<=steps;++i) {
        if(i%stride==0||i==steps) { sim.forward(); sample(m,d); }
        if(i==steps) break;
        double before=d->time;
        sim.step();
        if(!std::isfinite(d->time)||std::abs(d->time-before-dt)>1e-8*std::max(1.0,dt))
            throw std::runtime_error("Physics time reset or invalid step detected");
        for(int k=0;k<m->nq;++k) if(!std::isfinite(d->qpos[k])) throw std::runtime_error("Non-finite position");
        for(int k=0;k<m->nv;++k) if(!std::isfinite(d->qvel[k])) throw std::runtime_error("Non-finite velocity");
    }
    return 0;
}
}
