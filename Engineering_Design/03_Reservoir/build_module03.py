"""M03 conceptual 5 L reused PET bottle; millimetres, not a fabrication release.
Open neck insert, two vertically stacked float points, external pump suction dip tube.
Verify bottle bore, permitted suction lift, float fit and overflow drainage before use."""
import cadquery as cq
from cadquery import Vector
import json,math
from pathlib import Path
out=Path(__file__).parent;parts=[]
def add(n,g,s,c):
    assert s.isValid(),n
    parts.append((n,g,s,c));return s
def bs(x,y,z,dx,dy,dz):return cq.Workplane('XY').box(dx,dy,dz).translate((x,y,z)).val()
def box(n,g,x,y,z,dx,dy,dz,c):return add(n,g,bs(x,y,z,dx,dy,dz),c)
def sc(a,b,r):
    a,b=Vector(*a),Vector(*b);d=b-a
    return cq.Solid.makeCylinder(r,d.Length,a,d.normalized())
def cyl(n,g,a,b,r,c,ri=0):
    s=sc(a,b,r)
    if ri:s=s.cut(sc(a,b,ri))
    return add(n,g,s,c)
def tube(n,g,pts,r,c,ri=0):
    # Joined envelope with continuous bore via union/cut of tube path.
    def swept(rr):
        sol=sc(pts[0],pts[1],rr)
        for a,b in zip(pts[1:],pts[2:]):sol=sol.fuse(sc(a,b,rr)).fuse(cq.Solid.makeSphere(rr,Vector(*a)))
        return sol
    sh=swept(r)
    if ri:sh=sh.cut(swept(ri))
    return add(n,g,sh,c)
def rev(profile):
    return cq.Workplane('XZ').polyline(profile).close().revolve(360,(0,0),(0,1)).val()
# mounting base and spill catch tray; mount on shared chassis over safe drainage route.
base=cq.Workplane('XY').box(260,240,5).translate((0,0,2.5))
for x in [-120,120]:
 for y in [-110,110]:base=base.faces('>Z').workplane().pushPoints([(x,y)]).hole(6.5)
add('Chassis mounting plate','base',base.val(),'#84959c')
for x in [-120,120]:
 for y in [-110,110]:
  cyl('Chassis washer','base',(x,y,5),(x,y,6),7,'#b8c5ca',3.2)
  cyl('Chassis bolt','base',(x,y,6),(x,y,10),5,'#61747b')
tray=bs(0,0,8,230,210,6).fuse(bs(-113,0,28,4,210,34)).fuse(bs(113,0,28,4,210,34)).fuse(bs(0,-103,28,222,4,34)).fuse(bs(0,103,28,222,4,34))
tray=tray.cut(sc((109,60,25),(117,60,25),14))
add('Splash catch tray','tray',tray,'#779ca2')
for y in [-47,47]:box('EPDM bottle support pad','base',0,y,13,153,35,4,'#39474b')
# Nominal 5 L bottle: approximate internal cylinder radius 84, 218 tall, shoulder ~30.
# Full shell is one STEP solid; mesh split for inspection only.
outer=[(0,15),(72,15),(85,22)]
for z in [42,75,108,141,174,207]:
 outer.extend([(85,z-3),(82.5,z),(85,z+3)])
outer.extend([(85,235),(78,244),(54,258),(25,270),(25,284)])
inner=[(22,284),(22,270),(52.9,257.2),(77,243),(84,235)]
for z in reversed([42,75,108,141,174,207]):
 inner.extend([(84,z+3),(81.5,z),(84,z-3)])
inner.extend([(84,23),(71,16),(0,16)])
bottle=rev(outer+inner)
add('Repurposed 5L PET bottle','bottle',bottle,'#afcbd0')
# Neck grip collar is OPEN, not a screw cap. Adapter made to fit real neck.
cyl('Open neck collar','adapter',(0,0,277),(0,0,291),31,'#4f7484',25.3)
bridge=bs(0,0,292,59,14,5).cut(sc((-9,0,288),(-9,0,297),4.3)).cut(sc((11,0,288),(11,0,297),6.6))
add('Open bridge with stem and tube holes','adapter',bridge,'#4f7484')
# Clamp collar fastening representative; not pressure-tight.
for x in [-32,32]:
 box('Collar clamp lug','adapter',x,0,283,8,13,12,'#4f7484')
 cyl('Collar screw','adapter',(x,-8,283),(x,8,283),2.4,'#bfc9cb')
# Dual float stem, OD18 float, OD8 stem; insertion clearance nominal 44 mm neck
cyl('Dual-level switch stem','sensors',(-9,0,39),(-9,0,303),4,'#b6c3c9')
cyl('Stem mounting nut','adapter',(-9,0,295),(-9,0,299),7,'#9daeb3',4.2)
for g,z,c in [('low',63,'#d39a43'),('full',196,'#378b62')]:
 cyl(g+' float ring',g,(-9,0,z-8),(-9,0,z+8),9,c,4.6)
 for dz in [-13,13]:cyl(g+' retaining clip',g,(-9,0,z+dz-1),(-9,0,z+dz+1),5.2,'#6f8791',4)
# Dip tube to M04: 10mm ID concept 13mm OD. inlet gap at floor ~18mm.
tube('D suction pickup and neck elbow','outlet',[(11,0,34),(11,0,308),(32,0,329),(78,0,329)],6.5,'#326b91',5)
cyl('D pickup strainer envelope','outlet',(11,0,27),(11,0,39),8,'#78979d',5)
cyl('D detachable union','outlet',(77,0,329),(94,0,329),10,'#d5dbd8',5)
cyl('D hose connector','outlet',(94,0,329),(119,0,329),7,'#d5dbd8',5)
tube('D flexible suction hose','outlet',[(112,0,329),(150,0,329),(181,-22,305)],7.3,'#326b91',5)
cyl('D clamp','outlet',(113,0,329),(119,0,329),8.2,'#c3cbd0',7.3)
box('D clamp screw','outlet',116,8,329,6,5,5,'#a8b9be')
# C free discharge 12 mm above open neck; independent support on open collar.
tube('C filtered water inlet hose','inlet',[(-145,44,326),(-50,44,326),(0,19,326),(0,13,306)],7,'#3d98bf',5)
cyl('C inlet terminal nozzle','inlet',(0,13,322),(0,13,306),6,'#e0e7e5',5)
cyl('C clamp','inlet',(0,13,313),(0,13,319),7.8,'#bec9cd',7)
box('Inlet nozzle support','adapter',0,30,304,17,8,29,'#4f7484')
box('Nozzle retaining tab','adapter',0,20,317,17,16,4,'#4f7484')
# two wires from reed assembly -> external three-position connector, no PCB in wet zone
tube('Sensor signal bundle','wiring',[(-9,0,303),(-9,-18,323),(-18,-42,316),(-46,-57,300)],2.2,'#394950')
box('3-pin sensor plug','wiring',-53,-57,300,19,13,11,'#d8dcd2')
for dy in [-4,0,4]:cyl('Connector pin','wiring',(-63,-57+dy,300),(-69,-57+dy,300),1.1,'#b9a36f')
# broad removable straps and cradle uprights: do not crush thin PET
for x in [-97,97]:
 box('Cradle vertical rail','mount',x,0,105,5,25,188,'#687f89')
 box('Cradle bottom mounting flange','mount',x,0,12,27,38,4,'#687f89')
 for y in [-12,12]:cyl('Cradle fastener','mount',(x,y,14),(x,y,19),4,'#bcc7c9')
for z in [81,172]:
 cyl('Broad retaining strap','mount',(0,0,z-11),(0,0,z+11),89,'#425c6a',85.8)
 box('Quick release buckle','mount',0,-92,z,25,9,27,'#8e9ea3')
# Spill tray open drain; hose slopes down to lower external catch container, not pressurized.
for n,x0,x1,r,c in [('Drain flange',107,111,19,'#d6dedb'),('Drain gasket',111,113,18,'#35454b'),('Drain bulkhead',113,136,14,'#d6dedb'),('Drain nut',116,122,18,'#a8bbbb')]:
 cyl(n,'drain',(x0,60,25),(x1,60,25),r,c,12.5)
tube('25mm spill drain hose','drain',[(129,60,25),(156,60,25),(185,60,8)],15.5,'#739fa7',12.5)
cyl('Drain hose clamp','drain',(130,60,25),(136,60,25),16.5,'#c3cbd0',15.5)
# STEP assembly: one physical bottle body. Triangulate separately for inspection cut.
asm=cq.Assembly(name='Wildfire_M03_Reused_5L_Bottle_CONCEPT')
mesh=[]
def tess(g,s,c):
 v,f=s.tessellate(2.8,.6);mesh.append(dict(g=g,c=c,v=[[round(q.x,1),round(q.y,1),round(q.z,1)] for q in v],f=f))
for i,(n,g,s,c) in enumerate(parts):
 rgb=tuple(int(c[j:j+2],16)/255 for j in [1,3,5]);asm.add(s,name=f'{i+1:03d}_{n.replace(" ","_")}',color=cq.Color(*rgb))
 if g=='bottle':
  tess('bottle',s.intersect(bs(0,100,150,240,200,340)),c)
  tess('front',s.intersect(bs(0,-100,150,240,200,340)),c)
 else:tess(g,s,c)
fn=out/'Module_03_Reservoir.step';asm.export(str(fn))
re=cq.importers.importStep(str(fn));assert re.val().isValid()
print('STEP verified:',len(re.val().Solids()),'solids',fn.stat().st_size)
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
