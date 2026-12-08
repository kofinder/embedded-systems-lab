from coursekit.sim_core import IsaacSession
with IsaacSession("26_franka_robot") as sim:
    from isaacsim.storage.native import get_assets_root_path
    from isaacsim.core.experimental.prims import Articulation
    import isaacsim.core.experimental.utils.stage as stage_utils
    root=get_assets_root_path()
    if not root: raise RuntimeError("Isaac assets not reachable. Check the asset root/network configuration.")
    path=root+"/Isaac/Robots_Multiphysics/FrankaRobotics/FrankaPanda/franka/franka.usda"
    stage_utils.add_reference_to_stage(usd_path=path,path="/World/Franka")
    sim.step(60)
    robot=Articulation("/World/Franka")
    robot.set_dof_positions([-0.4,0.0,0.2,-1.2,0.0,1.0,0.1,0.04,0.04])
    sim.step(60)
