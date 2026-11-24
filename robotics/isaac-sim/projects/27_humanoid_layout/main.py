from coursekit.sim_core import IsaacSession
with IsaacSession("27_humanoid_layout") as sim:
    sim.group("Humanoid",(0,0,0))
    sim.cube("Humanoid/Torso",(0,0,1.2),0.45,(0.2,0.6,0.9))
    sim.sphere("Humanoid/Head",(0,0,1.65),0.17,(0.9,0.7,0.5))
    for side,sgn in [("Left",-1),("Right",1)]:
        sim.cube(f"Humanoid/{side}Arm",(sgn*0.43,0,1.15),0.3,(0.3,0.7,0.6))
        sim.cube(f"Humanoid/{side}Leg",(sgn*0.17,0,0.55),0.36,(0.3,0.4,0.8))
    sim.step(30)
