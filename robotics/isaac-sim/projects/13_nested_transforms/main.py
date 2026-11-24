from coursekit.sim_core import IsaacSession
with IsaacSession("13_nested_transforms") as sim:
    sim.group("Robot",(0.2,0,0.3))
    sim.cube("Robot/Base",(0,0,0),0.6,(0.4,0.5,0.6))
    sim.group("Robot/SensorRig",(0,0,0.5))
    sim.sphere("Robot/SensorRig/Marker",(0.15,0,0.1),0.10,(1,0.4,0.1))
    sim.step(10)
