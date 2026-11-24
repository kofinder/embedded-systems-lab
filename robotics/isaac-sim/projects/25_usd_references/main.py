from coursekit.sim_core import IsaacSession
from coursekit.offline import usd_scene
with IsaacSession("25_usd_references") as sim:
    asset=sim.output("assets/payload.usda")
    asset.write_text(usd_scene([{"name":"Prop","kind":"Cube","position":[0,0,0],"size":0.3}]),encoding="utf-8")
    sim.reference("ImportedPayload",asset)
    sim.step(10)
