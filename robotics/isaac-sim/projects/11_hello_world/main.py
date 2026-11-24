from coursekit.sim_core import IsaacSession
with IsaacSession("11_hello_world") as sim:
    sim.cube("HelloCube",(0,0,0.6),0.5,(0.2,0.7,0.9))
    sim.step(20)
