from coursekit.sim_core import IsaacSession
with IsaacSession("12_geometry_gallery") as sim:
    for i,shape in enumerate(["Cube","Sphere","Cylinder","Capsule"]):
        sim.shape(shape,f"Shape{i}",(i*0.75-1.2,0,0.8),0.4,(0.2+i*0.18,0.5,0.8-i*0.1))
    sim.step(25)
