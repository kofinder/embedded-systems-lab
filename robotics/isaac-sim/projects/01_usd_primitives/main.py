from coursekit.offline import write_usda
write_usda("01_usd_primitives", [
    {"name":"BlueCube", "kind":"Cube", "position":[0,0,0.5], "size":0.5},
    {"name":"TargetBall", "kind":"Sphere", "position":[1,0,0.7], "size":0.2},
])
