"""Shared CAD helpers; mm. Rebuild with CadQuery and Matplotlib."""
from pathlib import Path
import math
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.collections import PolyCollection

class Module:
    def __init__(self):
        self.parts = []
    def add(self, name, shape, color="#7793a2"):
        if not shape.isValid() or not shape.Solids():
            raise ValueError(f"Invalid or empty: {name}")
        self.parts.append((name, shape, color))
        return shape
    def box(self, name, center, size, color="#7793a2"):
        return self.add(name, cq.Workplane("XY").box(*size).translate(center).val(), color)
    def rod(self, name, a, b, rad, color="#336b88", bore=0):
        a, b = cq.Vector(*a), cq.Vector(*b)
        d = b - a
        s = cq.Solid.makeCylinder(rad, d.Length, a, d.normalized())
        if bore:
            s = s.cut(cq.Solid.makeCylinder(bore, d.Length, a, d.normalized()))
        return self.add(name, s, color)
    def base(self, x, y):
        s = cq.Workplane("XY").box(x,y,5).translate((0,0,2.5))
        pts = [(a*(x/2-12),b*(y/2-12)) for a in [-1,1] for b in [-1,1]]
        s = s.faces(">Z").workplane().pushPoints(pts).hole(5.5)
        return self.add("Baseplate, conceptual mounting holes", s.val(), "#708695")
    def shell(self, name, dx, dy, dz, center, color):
        # Open-shell enclosure with removable lid shown adjacent.
        x,y,z = center
        a = cq.Workplane("XY").box(dx,dy,dz).translate(center)
        b = cq.Workplane("XY").box(dx-6,dy-6,dz).translate((x,y,z+3))
        return self.add(name,a.cut(b).val(),color)
    def write(self, folder, stem, caption, notes, *, size=None):
        folder=Path(folder)
        step=folder/f"{stem}.step"
        a=cq.Assembly(name=stem+"_Concept")
        for i,(name,shape,color) in enumerate(self.parts):
            a.add(shape,name=f"{i+1:02d}_{''.join(c if c.isalnum() else '_' for c in name)}",color=cq.Color(*to_rgb(color)))
        a.export(str(step))
        self.verify_step(step)
        self.render(folder/f"{stem}.png",stem,caption,notes,size=size)
    def verify_step(self, step):
        read=cq.importers.importStep(str(step)).val()
        expected=sum(len(s.Solids()) for _,s,_ in self.parts)
        assert read.isValid() and len(read.Solids())==expected
        original=cq.Compound.makeCompound([s for _,s,_ in self.parts])
        l,r=original.BoundingBox(),read.BoundingBox()
        assert all(abs(getattr(l,k)-getattr(r,k))<1e-3 for k in ("xmin","xmax","ymin","ymax","zmin","zmax"))
        print(step.name,expected,"valid solids",tuple(round(getattr(r,k),1) for k in ('xlen','ylen','zlen')),flush=True)
    def render(self, dest, stem, caption, notes, *,size=None):
        # Orthographic triangle renderer: no FreeCAD GUI, same shapes as STEP.
        az,el=map(math.radians,(47,29))
        u=np.array([math.sin(az),-math.cos(az),0])
        v=np.array([-math.sin(el)*math.cos(az),-math.sin(el)*math.sin(az),math.cos(el)])
        toward=np.cross(v,u)
        light=np.array([0.25,-0.35,0.87])
        all_xyz=[]; all_face=[]; colors=[]
        for _,shape,color in self.parts:
            pts,faces=shape.tessellate(1.8,0.6)
            x=np.array([p.toTuple() for p in pts]); f=np.asarray(faces,dtype=int)
            if not len(f): continue
            xyz=x[f]; normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
            normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-9)
            shade=.67+.33*np.clip(normal@light,0,1)
            all_xyz.append(xyz); all_face.append(shade[:,None]*np.array(to_rgb(color)))
        xyz=np.concatenate(all_xyz); shades=np.concatenate(all_face)
        ix=np.argsort(xyz.mean(axis=1)@toward)
        screen=np.stack([xyz@u,xyz@v],axis=-1)
        fig=plt.figure(figsize=(10,6.1),dpi=105,facecolor="#f2f5f6")
        ax=fig.add_axes((.035,.20,.93,.62),facecolor="#f2f5f6")
        ax.add_collection(PolyCollection(screen[ix],facecolors=shades[ix],edgecolors="face",linewidths=.32,rasterized=True))
        ax.autoscale_view(); ax.set_aspect("equal"); ax.axis("off")
        if stem.startswith("Module_09"):
            for label, shape, _ in self.parts:
                if label[:2].isdigit():
                    b=shape.BoundingBox()
                    a=np.array([(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,b.zmax+25])
                    ax.text(a@u,a@v,label[:2],fontsize=8,ha="center",va="bottom",weight="bold",color="#172f40",bbox={"boxstyle":"round,pad=.18","facecolor":"#f4f7f8","edgecolor":"#7a929d","linewidth":.4},zorder=5)
        fig.text(.053,.925,stem.replace("_"," ").upper(),fontsize=19,weight="bold",color="#143448")
        fig.text(.055,.867,caption,fontsize=11,color="#355b73")
        fig.text(.055,.164,"CONCEPT ONLY  /  dimensions and routing to be verified",fontsize=9,weight="bold",color="#815124")
        for i,n in enumerate(notes):
            fig.text(.055,.119-.034*i,n,fontsize=9,color="#223943")
        fig.savefig(dest,facecolor=fig.get_facecolor(),metadata={"Title":stem,"Description":caption})
        plt.close(fig)
