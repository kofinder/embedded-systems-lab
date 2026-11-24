from coursekit.sim_core import IsaacSession
with IsaacSession("23_sensor_mount") as sim:
    sim.group("MobileBase",(0,0,0.4))
    sim.cube("MobileBase/Chassis",(0,0,0),0.7,(0.2,0.2,0.3))
    sim.group("MobileBase/Mast",(0,0,0.45))
    sim.camera("MobileBase/Mast/DepthCamera",(0,0,0.15),focal_length=18.0)
    sim.step(20)
