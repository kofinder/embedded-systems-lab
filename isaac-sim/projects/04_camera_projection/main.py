from coursekit.offline import write_json
# Educational pinhole camera: X-right, Y-down, Z-forward, positive Z only.
fx=fy=450.0; cx=320.0; cy=240.0
points=[(0.0,0.0,2.0),(0.25,0.1,2.0),(-0.25,-0.1,1.5)]
result=[]
for x,y,z in points:
    assert z>0
    result.append({"xyz":[x,y,z],"pixel":[cx+fx*x/z,cy+fy*y/z]})
write_json("04_camera_projection","pixels.json",result)
print(result)
