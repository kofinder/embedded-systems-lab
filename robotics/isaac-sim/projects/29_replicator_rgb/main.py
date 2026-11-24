from coursekit.sim_core import IsaacSession
with IsaacSession("29_replicator_rgb") as sim:
    import omni.replicator.core as rep
    rep.orchestrator.set_capture_on_play(False)
    target=rep.functional.create.cube(parent="/World",name="RepTarget")
    rep.functional.modify.semantics(target,{"class":"target_box"},mode="add")
    rep.functional.create.dome_light(intensity=500,parent="/World",name="RepLight")
    camera=rep.functional.create.camera(position=(3,3,3),look_at=(0,0,0),parent="/World",name="RepCam")
    product=rep.create.render_product(camera,(320,240),name="RepProduct")
    backend=rep.backends.get("DiskBackend")
    backend.initialize(output_dir=str(sim.output("rgb_frames")))
    writer=rep.writers.get("BasicWriter")
    writer.initialize(backend=backend,rgb=True,bounding_box_2d_tight=True)
    writer.attach(product)
    for i in range(3):
        print("Capturing frame",i)
        rep.orchestrator.step()
    rep.orchestrator.wait_until_complete()
    writer.detach()
    product.destroy()
