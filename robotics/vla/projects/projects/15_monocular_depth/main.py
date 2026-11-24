from vla_course.util import output
known_width_m=.08
focal_px=500.0
for apparent_width_px in (80,40,20):
    z=focal_px*known_width_m/apparent_width_px
    print(f'width={apparent_width_px}px -> estimated depth={z:.2f}m')
output('15_depth.json',{'focal_px':focal_px,'object_width_m':known_width_m,
                         'example_depth_m':2.0})
