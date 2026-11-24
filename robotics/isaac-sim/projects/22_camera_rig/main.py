from coursekit.sim_core import IsaacSession
with IsaacSession("22_camera_rig") as sim:
    sim.cube("SceneTarget",(0,0,0.6),0.5,(0.8,0.25,0.2))
    sim.camera("FrontCamera",(0,-3,1.8),focal_length=24.0)
    sim.camera("SideCamera",(3,0,1.8),focal_length=35.0)
    sim.step(20)
