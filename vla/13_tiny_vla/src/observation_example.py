from vla_core import scene, vision, language, observe
image = scene()
print('Image shape:', image.shape, 'dtype:', image.dtype)
print('Vision features:', vision(image))
print('Language features:', language('pick red'))
print('Observation:', observe(image, 'pick red', [0.0, 0.0]))
