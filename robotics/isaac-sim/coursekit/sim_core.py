"""NVIDIA Isaac Sim 6.2 standalone scene helper.

Import is intentionally delayed until AFTER SimulationApp launches; the course runner
must use Isaac Sim's python.sh, not your system Python.
"""
from __future__ import annotations
import os
from pathlib import Path

class IsaacSession:
    def __init__(self, project: str):
        self.project=project
        self.root=Path(__file__).resolve().parents[1] / "outputs" / project
        self.app=None

    def __enter__(self):
        from isaacsim import SimulationApp
        self.app=SimulationApp({
            "headless": os.getenv("ISAACSIM_HEADLESS","1") != "0",
            "width": 640,
            "height": 480,
        })
        import omni.usd
        from pxr import Gf, UsdGeom, UsdPhysics, UsdLux, UsdShade, Sdf
        self.Gf,self.UsdGeom,self.UsdPhysics,self.UsdLux,self.UsdShade,self.Sdf=Gf,UsdGeom,UsdPhysics,UsdLux,UsdShade,Sdf
        context=omni.usd.get_context()
        context.new_stage()
        self.stage=context.get_stage()
        UsdGeom.SetStageUpAxis(self.stage,UsdGeom.Tokens.z)
        UsdGeom.SetStageMetersPerUnit(self.stage,1.0)
        UsdGeom.Xform.Define(self.stage,"/World")
        physics=UsdPhysics.Scene.Define(self.stage,"/World/PhysicsScene")
        physics.CreateGravityDirectionAttr().Set(Gf.Vec3f(0,0,-1))
        physics.CreateGravityMagnitudeAttr().Set(9.81)
        sun=UsdLux.DistantLight.Define(self.stage,"/World/Sun")
        sun.CreateIntensityAttr().Set(1700.0)
        self.app.update()
        return self

    def __exit__(self, et, ev, tb):
        try:
            if self.stage:
                self.root.mkdir(parents=True,exist_ok=True)
                dst=self.root / "scene.usda"
                self.stage.GetRootLayer().Export(str(dst))
                print(f"Stage exported: {dst}")
        finally:
            if self.app is not None:
                self.app.close()
        return False

    def output(self, name):
        p=self.root / name
        p.parent.mkdir(parents=True,exist_ok=True)
        return p

    def _path(self, name):
        return name if name.startswith("/") else f"/World/{name}"

    def group(self,name,pos=(0,0,0)):
        x=self.UsdGeom.Xform.Define(self.stage,self._path(name))
        self.UsdGeom.XformCommonAPI(x.GetPrim()).SetTranslate(self.Gf.Vec3d(*pos))
        return x.GetPrim()

    def translate(self,name,pos):
        prim=self.stage.GetPrimAtPath(self._path(name))
        if not prim.IsValid(): raise KeyError(name)
        self.UsdGeom.XformCommonAPI(prim).SetTranslate(self.Gf.Vec3d(*pos))

    def shape(self,kind,name,pos,size,color=(0.5,0.5,0.8),dynamic=False,mass=1.0,collision=False):
        classes={
            "Cube":self.UsdGeom.Cube,
            "Sphere":self.UsdGeom.Sphere,
            "Cylinder":self.UsdGeom.Cylinder,
            "Capsule":self.UsdGeom.Capsule,
            "Cone":self.UsdGeom.Cone,
        }
        if kind not in classes: raise ValueError(f"Unsupported shape: {kind}")
        obj=classes[kind].Define(self.stage,self._path(name))
        if kind=="Cube": obj.CreateSizeAttr().Set(float(size))
        else: obj.CreateRadiusAttr().Set(float(size))
        obj.CreateDisplayColorAttr().Set([self.Gf.Vec3f(*color)])
        self.UsdGeom.XformCommonAPI(obj.GetPrim()).SetTranslate(self.Gf.Vec3d(*pos))
        if dynamic or collision:
            self.UsdPhysics.CollisionAPI.Apply(obj.GetPrim())
        if dynamic:
            self.UsdPhysics.RigidBodyAPI.Apply(obj.GetPrim())
            mass_api=self.UsdPhysics.MassAPI.Apply(obj.GetPrim())
            mass_api.CreateMassAttr().Set(float(mass))
        return obj.GetPrim()

    def cube(self,name,pos,size,color=(0.5,0.5,0.8),dynamic=False,mass=1.0,collision=False):
        return self.shape("Cube",name,pos,size,color,dynamic,mass,collision)

    def sphere(self,name,pos,radius,color=(0.5,0.5,0.8),dynamic=False,mass=1.0,collision=False):
        return self.shape("Sphere",name,pos,radius,color,dynamic,mass,collision)

    def ground(self):
        # Nonuniformly scale a cube into a 20 x 20 x 0.1 m collision slab.
        ground=self.cube("Ground",(0,0,-0.05),1,(0.6,0.6,0.6),collision=True)
        self.UsdGeom.XformCommonAPI(ground).SetScale(self.Gf.Vec3f(20,20,0.1))
        return ground

    def sphere_light(self,name,pos,intensity):
        obj=self.UsdLux.SphereLight.Define(self.stage,self._path(name))
        obj.CreateIntensityAttr().Set(float(intensity))
        obj.CreateRadiusAttr().Set(0.15)
        self.UsdGeom.XformCommonAPI(obj.GetPrim()).SetTranslate(self.Gf.Vec3d(*pos))
        return obj.GetPrim()

    def preview_material(self,prim,name,rgb,roughness):
        material=self.UsdShade.Material.Define(self.stage,self._path(f"Looks/{name}"))
        shader=self.UsdShade.Shader.Define(self.stage,self._path(f"Looks/{name}/Surface"))
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateInput("diffuseColor",self.Sdf.ValueTypeNames.Color3f).Set(self.Gf.Vec3f(*rgb))
        shader.CreateInput("roughness",self.Sdf.ValueTypeNames.Float).Set(float(roughness))
        shader.CreateOutput("surface",self.Sdf.ValueTypeNames.Token)
        material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(),"surface")
        self.UsdShade.MaterialBindingAPI.Apply(prim).Bind(material)
        return material

    def camera(self,name,pos,focal_length=24.0):
        camera=self.UsdGeom.Camera.Define(self.stage,self._path(name))
        camera.CreateFocalLengthAttr().Set(float(focal_length))
        camera.CreateClippingRangeAttr().Set(self.Gf.Vec2f(0.05,100.0))
        self.UsdGeom.XformCommonAPI(camera.GetPrim()).SetTranslate(self.Gf.Vec3d(*pos))
        return camera.GetPrim()

    def _joint(self,cls,name,a,b,axis=None,limits=None):
        joint=cls.Define(self.stage,self._path(name))
        joint.CreateBody0Rel().SetTargets([self.Sdf.Path(self._path(a))])
        joint.CreateBody1Rel().SetTargets([self.Sdf.Path(self._path(b))])
        if axis:
            joint.CreateAxisAttr().Set(axis)
        if limits:
            joint.CreateLowerLimitAttr().Set(float(limits[0]))
            joint.CreateUpperLimitAttr().Set(float(limits[1]))
        return joint

    def revolute(self,name,a,b,axis="Y",limits=(-90,90)):
        return self._joint(self.UsdPhysics.RevoluteJoint,name,a,b,axis,limits)

    def prismatic(self,name,a,b,axis="X",limits=(-0.5,0.5)):
        return self._joint(self.UsdPhysics.PrismaticJoint,name,a,b,axis,limits)

    def fixed(self,name,a,b):
        return self._joint(self.UsdPhysics.FixedJoint,name,a,b)

    def reference(self,name,asset_path):
        p=self.UsdGeom.Xform.Define(self.stage,self._path(name)).GetPrim()
        p.GetReferences().AddReference(str(asset_path))
        return p

    def step(self,frames=30):
        import omni.timeline
        timeline=omni.timeline.get_timeline_interface()
        if not timeline.is_playing():
            timeline.play()
        for _ in range(frames):
            self.app.update()
