from vla_core import scene, observe, fuse, teacher, validate_action
for command in ('pick red', 'pick blue'):
    obs = observe(scene(), command, [0.0, 0.0])
    print(command, 'fused:', fuse(obs), 'raw:', teacher(obs), 'bounded:', validate_action(teacher(obs)))
