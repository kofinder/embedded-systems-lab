from coursekit.sim_core import IsaacSession
with IsaacSession("17_mass_comparison") as sim:
    sim.ground()
    for i,mass in enumerate([0.1,1.0,4.0]):
        sim.cube(f"Mass{i}",(i*0.8-0.8,0,1.5),0.3,(0.2+i*0.2,0.4,0.6),dynamic=True,mass=mass)
    sim.step(180)
