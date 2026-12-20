"""M05 concept: dual pan/tilt lances, fixed NC valves; mm. Not fabrication or pressure certification."""
import cadquery as cq
from cadquery import Vector
from pathlib import Path
import json, math
out=Path(__file__).parent
parts=[]
def add(n,g,s,c):
    assert s.isValid(),n
    parts.append((n,g,s,c));return s
def box(n,g,x,y,z,a,b,h,c):
    return add(n,g,cq.Workplane('XY').box(a,b,h).translate((x,y,z)).val(),c)
def cyl(n,g,a,b,r,c,ri=0):
    a,b=Vector(*a),Vector(*b);d=b-a
    s=cq.Solid.makeCylinder(r,d.Length,a,d.normalized())
    if ri:s=s.cut(cq.Solid.makeCylinder(ri,d.Length,a,d.normalized()))
    return add(n,g,s,c)
def tube(n,g,pts,r,c,ri=0):
    # Simplified flexible hose envelope; actual bend radius must be checked.
    for i,(a,b) in enumerate(zip(pts,pts[1:])):cyl(n+str(i),g,a,b,r,c,ri)
    for i,p in enumerate(pts[1:-1]):add(n+' bend '+str(i),g,cq.Solid.makeSphere(r,Vector(*p)),c)
steel='#a9b9bf'; dark='#34434b'; brass='#bd9958'; blue='#3389af'; green='#388a79'; black='#292f38'
base=cq.Workplane('XY').box(460,320,6).faces('>Z').workplane().pushPoints([(x,y) for x in [-215,215] for y in [-145,145]]).hole(6.5)
add('Shared removable plate','base',base.val(),'#899ca6')
for x in [-215,215]:
    for y in [-145,145]:
        cyl('M6 washer','base',(x,y,3),(x,y,4),7,steel,3)
        cyl('M6 bolt head','base',(x,y,4),(x,y,8),5,dark)
# manifold axis x, supply enters along y from rear
cyl('E supply union','plumbing',(0,-182,22),(0,-160,22),11,steel,5)
cyl('E supply hose','plumbing',(0,-160,22),(0,-125,22),8,blue,5)
box('T junction body','plumbing',0,-125,22,28,24,24,brass)
for x in [-140,140]:
    side='L' if x<0 else 'R'
    cyl('Manifold branch','plumbing',(0,-125,22),(x,-125,22),8,blue,5)
    box('Elbow fitting','plumbing',x,-125,22,22,22,22,brass)
    cyl('Valve inlet adapter','plumbing',(x,-125,22),(x,-110,22),8,brass,5)
    box('Valve mounting foot','valves',x,-91,6,68,46,6,dark)
    for dx in [-28,28]:
        cyl('Valve bracket screw','valves',(x+dx,-91,9),(x+dx,-91,13),4,steel)
    # body ports represent nominal bores; exact internal geometry not modeled
    body=cq.Workplane('XY').box(38,40,30).translate((x,-90,24)).val()
    bore=cq.Solid.makeCylinder(5,40,Vector(x,-110,22),Vector(0,1,0))
    add('NC valve body '+side,'valves',body.cut(bore),brass)
    cyl('Valve coil stem','valves',(x,-90,39),(x,-90,45),11,steel)
    box('12V NC coil '+side,'valves',x,-90,60,38,34,30,black)
    box('Coil connector','valves',x+24,-90,60,10,20,18,dark)
    cyl('Outlet barb','valves',(x,-70,22),(x,-53,22),8,brass,5)
    cyl('Hose clamp','valves',(x,-60,22),(x,-55,22),9,steel,8)
    # base and pan bearing
    box('Motor platform','fixed',x,35,9,104,98,12,dark)
    for dx in [-44,44]:
        for dy in [-40,40]:
            cyl('Platform fastener','fixed',(x+dx,35+dy,15),(x+dx,35+dy,19),4,steel)
    box('Pan servo body '+side,'fixed',x,35,35,42,22,40,black)
    for dx in [-39,39]:
        box('Turntable support post','fixed',x+dx,35,35,12,70,40,dark)
    cyl('Pan bearing outer ring','fixed',(x,35,55),(x,35,64),46,steel,34)
    cyl('Pan horn','fixed',(x,35,55),(x,35,65),13,brass)
    g=side+'_pan'
    cyl('Rotating platform',g,(x,35,64),(x,35,71),42,green)
    for dx in [-33,33]:
        box('Tilt yoke arm',g,x+dx,35,100,8,38,58,green)
        cyl('Tilt support bearing',g,(x+dx-5,35,125),(x+dx+5,35,125),10,steel,5)
    box('Tilt servo '+side,g,x+47,35,110,21,42,40,black)
    box('Tilt servo mounting tab',g,x+46,35,87,28,48,5,dark)
    for yy in [15,55]:
        cyl('Tilt servo tab screw',g,(x+46,yy,89.5),(x+46,yy,93),3,steel)
    # pivot / rotating cradle
    g=side+'_tilt'
    cyl('Tilt axle',g,(x-39,35,125),(x+39,35,125),5,steel)
    cyl('Tilt drive horn',g,(x+38,35,125),(x+41,35,125),12,brass)
    box('Lance cradle',g,x,35,135,38,42,18,dark)
    for y in [20,50]:
        cyl('Lance clamp',g,(x,y-4,145),(x,y+4,145),12,green,7)
        for dx in [-13,13]:
            cyl('Clamp screw',g,(x+dx,y,141),(x+dx,y,150),2.8,steel)
    cyl('200mm spray lance '+side,g,(x,0,145),(x,200,145),6.5,steel,4.5)
    cyl('Hose-to-lance adapter',g,(x,-15,145),(x,0,145),8,brass,4.5)
    cyl('Lance hose clamp',g,(x,-14,145),(x,-8,145),9,steel,8)
    cyl('Nozzle coupling',g,(x,200,145),(x,211,145),10,brass,4)
    a=Vector(x,211,145); nozzle=cq.Solid.makeCone(10,4,13,a,Vector(0,1,0)).cut(cq.Solid.makeCylinder(1.5,13,a,Vector(0,1,0)))
    add('Replaceable nozzle '+side,g,nozzle,brass)
    # Flexible service loop: nominal path only; no physical flexibility or collisions certified.
    tube('Flexible hose '+side,side+'_hose',[(x,-53,22),(x,-38,22),(x,-22,35),(x,-20,68),(x,-36,95),(x,-45,126),(x,-35,145),(x,-15,145)],8,blue,5)
    # electrical wire envelopes on dry side, disconnected at connectors for service
    tube('Valve loom '+side,'wires',[(x+29,-90,60),(x+39,-90,60),(x+47,-95,13),(x+47,-135,13),(0,-135,13)],2.5,black)
    tube('Pan loom '+side,'wires',[(x,22,29),(x,-10,15),(x,-135,12),(0,-135,12)],2,black)
    tube('Tilt loom '+side,side+'_cable',[(x+58,35,105),(x+66,35,82),(x+68,15,50),(x+68,-5,20),(x+47,-40,12)],2,black)
box('Dry-side electrical connector', 'wires',0,-142,13,58,22,18,black)
# save compound with named solids and colors
assy=cq.Assembly(name='Module_05')
mesh=[]
for i,(n,g,s,c) in enumerate(parts):
    rgb=tuple(int(c[j:j+2],16)/255 for j in (1,3,5))
    assy.add(s,name=f'{i:03d}_{n}',color=cq.Color(*rgb))
    vs,fs=s.tessellate(3.0,0.65)
    mesh.append(dict(n=n,g=g,c=c,v=[[round(a,2) for a in v.toTuple()] for v in vs],f=[list(f) for f in fs]))
assy.save(str(out/'Module_05_Valves_and_Nozzles.step'))
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
print(len(parts),'parts',sum(len(m['f']) for m in mesh),'triangles')
