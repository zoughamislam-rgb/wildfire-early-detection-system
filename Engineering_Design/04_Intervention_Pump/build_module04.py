"""M04 EF2200-class intervention pump concept. All dimensions mm. D suction, E regulated pressure, R open reservoir return. Verify actual components before fabrication."""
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
base=cq.Workplane('XY').box(330,300,6)
base=base.faces('>Z').workplane().pushPoints([(x,y) for x in [-150,150] for y in [-135,135]]).hole(6.5)
add('Mounting plate','base',base.val(),'#8a9ca0')
for x in [-150,150]:
    for y in [-135,135]:
        box('Rubber pad','base',x,y,-6,18,18,6,'#57666a')
        cyl('Chassis washer','base',(x,y,3),(x,y,4),7,'#bcc7c9',3.2)
        cyl('Chassis fastener','base',(x,y,4),(x,y,9),5,'#6e8085')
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
# Interface hose envelopes with real straight-segment bores; fittings/threads conceptual.
def tube(n,g,pts,r,c,ri=5):
    def swept(rr):
        v=[Vector(*p) for p in pts]
        a=v[0];b=v[1];d=b-a;s=cq.Solid.makeCylinder(rr,d.Length,a,d.normalized())
        for a,b in zip(v[1:],v[2:]):
            d=b-a;s=s.fuse(cq.Solid.makeCylinder(rr,d.Length,a,d.normalized())).fuse(cq.Solid.makeSphere(rr,a))
        return s
    return add(n,g,swept(r).cut(swept(ri)),c)
def clamp(n,g,a,b,r):
    cyl(n,g,a,b,r+1.1,'#c4cdd0',r)
def nut(n,g,a,b,r,ri=0):return cyl(n,g,a,b,r,'#bec9c7',ri)
# D suction to tank pickup, separate optional strainer envelope upstream.
tube('D suction hose','inlet',[(-65,87,55),(-95,87,55),(-118,112,55),(-118,157,55)],7,'#4a99b5')
clamp('Inlet clamp','inlet',(-65,87,55),(-71,87,55),7)
cyl('D detachable union','inlet',(-118,152,55),(-118,172,55),10,'#bac7c8',5)
# Outlet manifold and pressure measurement ports
tube('Pump discharge jumper','pressure',[(65,87,55),(90,87,55),(102,99,55)],7,'#35799c')
clamp('Discharge clamp','pressure',(65,87,55),(71,87,55),7)
# tee manifold body as actual bores; a single E branch, R tee and gauge/sensor stubs
m=cq.Workplane('XY').box(32,62,24).translate((105,117,55)).val()
for a,b,r in [((105,84,55),(105,151,55),5),((89,99,55),(139,99,55),5),((105,110,55),(105,110,74),4),((105,133,55),(105,133,74),4)]:
    a,b=Vector(*a),Vector(*b);d=b-a;m=m.cut(cq.Solid.makeCylinder(r,d.Length,a,d.normalized()))
add('Pressure tee manifold','pressure',m,'#bca57d')
# connectors to E; pipe outlet directed toward nozzle assembly
cyl('E outlet adapter','pressure',(105,148,55),(105,164,55),8,'#d1d8d6',5)
cyl('E detachable coupling','pressure',(105,163,55),(105,181,55),10,'#b6c5ca',5)
# gauge above manifold, sensing port
cyl('Gauge stem','gauge',(105,110,67),(105,110,119),6,'#c4c9c8',3)
cyl('Gauge housing','gauge',(105,102,133),(105,115,133),22,'#596a72')
cyl('Gauge dial','gauge',(105,115,133),(105,116,133),19,'#e8ebe4')
box('Gauge needle','gauge',105,116.4,138,1.5,1,14,'#ad4c41',0)
for ang in range(0,360,45):
    import math
    a=math.radians(ang);x=105+16*math.sin(a);z=133+16*math.cos(a)
    box('Gauge tick','gauge',x,116.6,z,1.3,1,2.3,'#5c666b')
# 0–10 bar pressure sensor with threaded stub and electrical connector
cyl('Transducer stem','sensor',(105,133,67),(105,133,81),6,'#b9a178',3)
cyl('Transducer body','sensor',(105,133,81),(105,133,105),10,'#b7c4c6')
box('Transducer plug','sensor',105,133,112,20,17,14,'#4d6069',2)
hose('Sensor cable','sensor',[(105,133,119),(115,133,130),(145,145,130),(162,145,130)],2,'#303b42')
box('Sensor mating connector','sensor',169,145,130,15,12,10,'#d8dbd1',1)
# Mechanical bypass regulator (generic envelope): inlet from pressure manifold, independent return.
cyl('Bypass inlet adapter','return',(121,99,55),(132,99,55),8,'#c0c9c9',5)
body=cq.Workplane('XY').box(30,34,34).translate((147,99,55)).val()
for a,b in [((130,99,55),(148,99,55)),((147,99,38),(147,80,55))]:
    a,b=Vector(*a),Vector(*b);d=b-a;body=body.cut(cq.Solid.makeCylinder(5,d.Length,a,d.normalized()))
add('Bypass regulator body','return',body,'#bca57d')
cyl('Regulator spring housing','return',(147,99,72),(147,99,99),13,'#758d94')
cyl('Regulator adjustment knob','return',(147,99,99),(147,99,108),18,'#394e5a')
cyl('R return barb','return',(147,82,55),(147,67,55),8,'#bdc7c5',5)
tube('R return hose','return',[(147,67,55),(147,40,55),(146,5,55),(165,-18,55),(181,-18,55)],7,'#5eaa91')
clamp('Return hose clamp','return',(147,73,55),(147,67,55),7)
cyl('R return union','return',(179,-18,55),(196,-18,55),10,'#b9c7c7',5)
# plumbing brackets, clip supports, rubber-lined P-clamp representations
for x,y,g in [(-118,132,'inlet'),(105,125,'pressure'),(147,25,'return')]:
    box('Plumbing support upright','supports',x,y,25,15,18,44,'#809299',2)
    box('Plumbing support foot','supports',x,y,6,27,28,6,'#809299',2)
    cyl('Support retaining bolt','supports',(x+9,y,9),(x+9,y,14),4,'#c8cecb')
    if g!='pressure':cyl('Rubber-lined hose support','supports',(x,y-5,55),(x,y+5,55),9,'#647b82',7)
# regulator support bracket
box('Regulator support','supports',147,99,23,22,30,40,'#809299',2)
# power cable with two pin plug and inline fuse holder concept
hose('Positive motor lead','power',[(-10,-104,70),(-15,-128,45),(-24,-140,35)],2,'#b94e46')
box('Inline fuse holder','power',-24,-151,35,15,22,12,'#465762',2)
hose('Fused positive lead','power',[(-24,-162,35),(-12,-175,27)],2,'#b94e46')
hose('Negative motor lead','power',[(10,-104,70),(15,-132,45),(12,-175,27)],2,'#333c40')
box('Power connector','power',0,-180,27,30,19,14,'#d8d9cd',2)
for x in [-8,8]:cyl('Power contact','power',(x,-189,27),(x,-195,27),2.5,'#bba477')
asm=cq.Assembly(name='Wildfire_Module_04_Intervention_Pump_CONCEPT')
mesh=[]
for i,(n,g,s,c) in enumerate(parts):
    rgb=tuple(int(c[j:j+2],16)/255 for j in [1,3,5])
    asm.add(s,name=f'{i+1:03d}_{n.replace(" ","_")}',color=cq.Color(*rgb))
    v,f=s.tessellate(3,.65);mesh.append({'g':g,'c':c,'v':[[round(p.x,1),round(p.y,1),round(p.z,1)] for p in v],'f':f})
fn=out/'Module_04_Intervention_Pump.step';asm.export(str(fn))
re=cq.importers.importStep(str(fn));assert re.val().isValid()
print('Verified STEP:',len(re.val().Solids()),'solids',fn.stat().st_size)
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
