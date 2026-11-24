from coursekit.offline import write_usda, write_json
objects=[
    {"name":"Table", "kind":"Cube", "position":[0,0,0.6], "size":1.0},
    {"name":"PickTarget", "kind":"Cube", "position":[0.4,0.2,1.1], "size":0.1},
    {"name":"DropZone", "kind":"Sphere", "position":[-0.4,0.2,1.1], "size":0.12},
]
write_usda("02_scene_layout",objects)
write_json("02_scene_layout","object_inventory.json",objects)
