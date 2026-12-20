"""Conceptual 12 V diaphragm transfer pump, dimensions in mm.
EF2200-class envelope only; confirm actual pump, fittings and mounting before manufacture.
Local +Y points toward Module 01. The A/B hose interfaces are 43 mm apart provisionally."""
import cadquery as cq
from cadquery import Vector
from pathlib import Path
import json
out=Path(__file__).parent
parts=[]
def add(name,g,shape,c):
    assert shape.isValid(),name
    parts.append((name,g,shape,c));return shape
def box(name,g,x,y,z,dx,dy,dz,c,r=0):
    w=cq.Workplane('XY').box(dx,dy,dz)
    if r:w=w.edges('|Z').fillet(r)
    return add(name,g,w.translate((x,y,z)).val(),c)
def cyl(name,g,a,b,r,c,ri=0):
    a,b=Vector(*a),Vector(*b);d=b-a
    sh=cq.Solid.makeCylinder(r,d.Length,a,d.normalized())
    if ri:sh=sh.cut(cq.Solid.makeCylinder(ri,d.Length,a,d.normalized()))
    return add(name,g,sh,c)
def hose(name,g,points,r,c):
    for i,(a,b) in enumerate(zip(points,points[1:])):cyl(f'{name}_{i+1}',g,a,b,r,c)
    for i,p in enumerate(points[1:-1]):add(f'{name}_bend{i+1}',g,cq.Solid.makeSphere(r,Vector(*p)),c)
def barb(name,g,a,b,c='#b9a178'):
    a,b=Vector(*a),Vector(*b);d=(b-a).normalized()
    cyl(name,g,a.toTuple(),b.toTuple(),8,c,4.7)
    for f in [0.25,.5,.75]:
        p=a+(b-a)*f;cyl(name+'_rib',g,p.toTuple(),(p+d*2).toTuple(),9,c,4.7)
# Removable base
base=cq.Workplane('XY').box(160,250,6)
base=base.faces('>Z').workplane().pushPoints([(x,y) for x in [-66,66] for y in [-110,110]]).hole(6.5)
add('Mounting plate','base',base.val(),'#8a9ca0')
for x in [-66,66]:
    for y in [-110,110]:box('Rubber pad','base',x,y,-6,18,18,6,'#57666a')
# Vibration-isolated foot assemblies
for y in [-37,20]:
    box('Mount bracket','mount',0,y,10,106,24,14,'#73858a',3)
    for x in [-41,41]:
        box('Rubber isolation foot','mount',x,y,17,23,28,14,'#363f43',4)
        cyl('Mount bolt','mount',(x,y,21),(x,y,27),5,'#b8c5c8')
    box('Motor saddle crossbar','mount',0,y,26,80,18,10,'#454f54',2)
# Motor cylindrical body (approx 216 x 102 x 92 pump envelope)
cyl('Motor shell','motor',(0,-101,55),(0,43,55),35,'#3c4b52')
cyl('Motor end cap','motor',(0,-108,55),(0,-101,55),33,'#53656d')
cyl('Motor coupling collar','motor',(0,37,55),(0,50,55),38,'#59666a')
# axial bands + plate (a visual label surface, not manufacturer marking)
for y in [-91,25]:cyl('Motor band','motor',(0,y,55),(0,y+4,55),36,'#687b80')
box('Motor label plate','motor',0,-40,90.3,37,76,1.5,'#b3c8cb',2)
# pump manifold / head
cyl('Diaphragm head rear','head',(0,50,55),(0,68,55),43,'#3c505b')
cyl('Diaphragm chamber body','head',(0,68,55),(0,94,55),43,'#506b77')
box('Manifold body','head',0,88,55,98,24,67,'#49606c',7)
cyl('Head cover','head',(0,98,55),(0,108,55),33,'#344b57')
for x,z in [(-29,32),(29,32),(-29,78),(29,78)]:
    cyl('Head screw','head',(x,98,z),(x,102,z),3.7,'#c0c5c1')
# pressure switch (integrated on candidate class)
box('Pressure switch cover','head',0,75,92,40,32,17,'#334a56',4)
# left suction and right discharge ports; exact thread/axes to verify
barb('Suction adapter','inlet',(-47,87,55),(-65,87,55))
barb('Discharge adapter','outlet',(47,87,55),(65,87,55))
# Two flexible hose service loops route toward same module face. 43 mm spacing matches M01 concept.
hose('Suction hose A','inlet',[(-65,87,55),(-77,87,55),(-77,123,55),(-63,143,55),(-21.5,151,55),(-21.5,168,55)],6,'#368fb9')
hose('Discharge hose B','outlet',[(65,87,55),(77,87,55),(77,123,55),(63,143,55),(21.5,151,55),(21.5,168,55)],6,'#3e779a')
# Conceptual union collars at open interface, not actual thread geometries
cyl('A inlet union','inlet',(-21.5,166,55),(-21.5,181,55),9,'#b7c9cb',4.7)
cyl('B outlet union','outlet',(21.5,166,55),(21.5,181,55),9,'#b7c9cb',4.7)
# Two electrical motor leads, routed rearward into a conceptual two-pin plug
for x,col in [(-10,'#ba4945'),(10,'#3b444c')]:
    hose('Power lead '+str(x),'power',[(x,-104,70),(x,-121,68),(x,-133,39),(x,-148,27)],2,col)
box('Two-pin power plug','power',0,-153,27,29,18,15,'#d7d9ca',2)
for x in [-8,8]:cyl('Plug contact','power',(x,-162,27),(x,-168,27),2.5,'#b9a178')
asm=cq.Assembly(name='Wildfire_Module_02_Transfer_Pump_CONCEPT')
mesh=[]
for i,(name,g,shape,c) in enumerate(parts):
    rgb=tuple(int(c[j:j+2],16)/255 for j in [1,3,5])
    asm.add(shape,name=f'{i+1:03d}_{name.replace(" ","_")}',color=cq.Color(*rgb))
    v,f=shape.tessellate(2.4,.32)
    mesh.append({'g':g,'c':c,'v':[[round(p.x,2),round(p.y,2),round(p.z,2)] for p in v],'f':f})
fn=out/'Module_02_Transfer_Pump.step'
asm.export(str(fn))
loaded=cq.importers.importStep(str(fn))
assert loaded.val().isValid()
print('STEP validated:',len(loaded.val().Solids()),'solids',fn.stat().st_size,'bytes')
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
