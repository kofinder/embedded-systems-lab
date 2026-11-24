from coursekit.sim_core import IsaacSession
with IsaacSession("15_lights") as sim:
    sim.cube("Subject",(0,0,0.8),0.8,(0.7,0.7,0.8))
    sim.sphere_light("FillLeft",(-1.8,0.5,2),900)
    sim.sphere_light("FillRight",(1.8,-0.5,2),500)
    sim.step(20)
