from coursekit.sim_core import IsaacSession
with IsaacSession("18_collision_obstacles") as sim:
    sim.ground()
    sim.cube("Wall",(0.8,0,0.75),0.7,(0.8,0.3,0.3),collision=True)
    for i in range(3):
        sim.cube(f"Dynamic{i}",(0,0,1.0+i*0.42),0.38,(0.3,0.4+i*0.15,0.8),dynamic=True,mass=0.5)
    sim.step(200)
