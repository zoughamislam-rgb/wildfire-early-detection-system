"""Module 06: fixed multisensor tower. Millimetres, nominal packaging only."""
import cadquery as cq
from cadquery import Vector
from pathlib import Path
import json,math
out=Path(__file__).parent;parts=[]
steel='#a6b7bf'; dark='#35434b'; pcb='#237d70'; black='#253039'; white='#e0e6e7'; brass='#c2a166'; blue='#3c85b4'; orange='#c67a39'
def add(n,g,s,c):
    assert s.isValid(),n
    parts.append((n,g,s,c));return s
def box(n,g,x,y,z,a,b,h,c,yaw=0,pivot=None):
    s=cq.Workplane('XY').box(a,b,h).translate((x,y,z)).val()
    if yaw:
        px,py,pz=pivot;s=s.rotate((px,py,pz),(px,py,pz+1),yaw)
    return add(n,g,s,c)
def cyl(n,g,a,b,r,c,ri=0,yaw=0,pivot=None):
    A,B=Vector(*a),Vector(*b);d=B-A;s=cq.Solid.makeCylinder(r,d.Length,A,d.normalized())
    if ri:s=s.cut(cq.Solid.makeCylinder(ri,d.Length,A,d.normalized()))
    if yaw:
        px,py,pz=pivot;s=s.rotate((px,py,pz),(px,py,pz+1),yaw)
    return add(n,g,s,c)
def cable(n,g,pts,r,c):
    for i,(a,b) in enumerate(zip(pts,pts[1:])):cyl(n+str(i),g,a,b,r,c)
    for i,p in enumerate(pts[1:-1]):add(n+'bend'+str(i),g,cq.Solid.makeSphere(r,Vector(*p)),c)
# Base 140 x 160 fits the nominal M05 central gap; independent chassis attachment pending.
base=cq.Workplane('XY').box(140,160,6).faces('>Z').workplane().pushPoints([(x,y) for x in [-60,60] for y in [-70,70]]).hole(6.5)
add('Removable baseplate','base',base.val(),steel)
for x in [-60,60]:
    for y in [-70,70]:
        cyl('M6 mounting washer','base',(x,y,3),(x,y,4),6.5,steel,3)
        cyl('M6 fastener','base',(x,y,4),(x,y,9),4.5,dark)
# square aluminum tube mast and foot
box('Mast foot','mast',0,0,7,62,62,8,dark)
mast=cq.Workplane('XY').box(30,30,264).translate((0,0,143)).val().cut(cq.Workplane('XY').box(24,24,264).translate((0,0,143)).val())
add('30mm hollow mast','mast',mast,steel)
for x in [-24,24]:
    for y in [-24,24]:cyl('Mast bolt','mast',(x,y,11),(x,y,15),3.5,steel)
for x in [-17,17]:box('Foot gusset','mast',x,0,26,6,38,30,dark)
# Dry-side openable junction box, with representative acquisition board and lid
box('Junction box floor','junction',0,-30,22,112,56,4,dark)
for x in [-54,54]:box('Junction side','junction',x,-30,42,4,56,40,dark)
for y in [-56,-4]:box('Junction wall','junction',0,y,42,104,4,40,dark)
box('Removable lid','lid',0,-30,64,112,56,4,steel)
for x in [-48,48]:
    for y in [-50,-10]:cyl('Lid screw','lid',(x,y,66),(x,y,69),2.5,dark)
box('Acquisition carrier PCB','electronics',0,-30,30,92,43,2,pcb)
for x in [-40,40]:
    for y in [-46,-14]:cyl('PCB spacer','electronics',(x,y,24),(x,y,29),2.5,brass)
box('ADS1115 breakout','electronics',-25,-30,34,26,18,2,blue)
box('ADC IC','electronics',-25,-30,36,7,5,2,black)
for x in [-36,-31,-26,-21,-16]:box('ADC terminal','electronics',x,-22,37,2.1,3,5,brass)
box('MQ input divider PCB','electronics',19,-30,34,28,18,2,pcb)
for x in [13,23]:box('Divider resistor','electronics',x,-30,37,7,3,2,orange)
box('Filtered power terminal','electronics',31,-45,37,24,8,11,black)
cyl('Main harness gland','junction',(25,-58,40),(25,-70,40),8,black,4)
cable('M07 harness','junction',[(25,-70,40),(25,-85,40),(25,-90,20)],3.5,black)
# Shift junction behind mast; raised on four base-mounted supports.
parts[:]=[(n,g,sh.translate((0,-18,0)) if g in ('junction','lid','electronics') else sh,c) for n,g,sh,c in parts]
for x in [-45,45]:
    for y in [-65,-30]:
        cyl('Enclosure base standoff','base',(x,y,3),(x,y,20),4,steel)
        cyl('Enclosure mounting fastener','junction',(x,y,20),(x,y,24),2.5,dark)
# optical crossbeam and adjustable brackets
box('Optical support crossbar','optics',0,10,243,130,18,12,dark)
for i,(x,yaw) in enumerate([(-46,25),(0,0),(46,-25)]):
    p=(x,22,250);g=['left','centre','right'][i]
    box('Detector mounting angle '+g,g,x,15,250,35,6,40,steel,yaw,p)
    box('IR analog board '+g,g,x,21,250,30,2,22,pcb,yaw,p)
    box('Photodiode package '+g,g,x,25,254,8,6,8,black,yaw,p)
    cyl('Optical lens '+g,g,(x,28,254),(x,31,254),3,blue,yaw=yaw,pivot=p)
    box('Signal connector '+g,g,x,25,241,9,6,7,white,yaw,p)
    for dx in [-11,11]:cyl('Board fixing '+g,g,(x+dx,22,247),(x+dx,25,247),1.7,brass,yaw=yaw,pivot=p)
    # shallow open sun hood, no lens/filter promises
    box('Hood roof '+g,g,x,31,265,36,25,3,dark,yaw,p)
    for dx in [-17,17]:box('Hood side '+g,g,x+dx,31,254,2,25,23,dark,yaw,p)
    cable('Detector leads '+g,'wiring',[(x,20,240),(x,4,225),(0,0,220)],1.4,black)
# MLX90614 TO39 forward-facing board; shield is open in front
box('MLX bracket','thermal',0,8,283,30,12,34,dark)
box('MLX90614 breakout','thermal',0,16,286,24,2,26,pcb)
cyl('TO39 body','thermal',(0,17,289),(0,27,289),4.6,steel)
cyl('IR aperture','thermal',(0,27,289),(0,27.6,289),2.5,black)
box('MLX cable header','thermal',0,19,275,10,5,5,white)
box('Optical rain roof','thermal',0,21,310,42,35,3,steel)
cable('MLX SMBus cable','wiring',[(0,19,272),(0,0,268),(0,0,220)],1.8,black)
# Environmental side brackets, gas heater thermally separated from ambient sensing.
for x in [-45,45]:box('Environment offset arm','environment',x/2,0,171,55,16,6,dark)
# left DHT22 open ventilated shield
box('DHT22 carrier','ambient',-49,0,172,30,28,3,pcb)
box('DHT22 housing','ambient',-49,0,190,16,10,25,white)
for z in range(181,200,4):box('DHT22 vent','ambient',-49,5.2,z,12,0.7,1.5,black)
for z in [176,207,218]:box('Vent shield louver','ambient',-49,0,z,44,42,2,steel)
for x in [-68,-30]:
    for y in [-16,16]:cyl('Shield spacer','ambient',(x,y,177),(x,y,219),1.8,brass)
cable('Ambient leads','wiring',[(-49,0,176),(-32,-5,164),(0,0,160)],1.4,black)
# right gas sensor upright with open airflow below cap
box('MQ-2 breakout','gas',49,0,178,32,24,2,pcb)
cyl('Sensor metal can','gas',(49,0,179),(49,0,202),9.5,steel)
cyl('MQ-2 screened top','gas',(49,0,202),(49,0,203),8.5,dark)
for x in [-12,-6,0,6,12]:box('MQ screen line','gas',49+x/2,0,203.3,.6,13,0.5,steel)
box('Gas module analog connector','gas',49,-10,183,12,5,5,white)
box('Gas sensor rain cap','gas',49,0,218,42,40,3,steel)
for x in [31,67]:box('Gas rain cap standoff','gas',x,-16,198,3,3,40,dark)
cable('Gas power analog harness','wiring',[(49,-10,180),(43,-10,168),(0,0,160)],2.0,black)
# cable trunk on back, clip straps, plug
cable('Mast cable trunk','wiring',[(0,-17,267),(0,-17,220),(0,-17,160),(0,-17,80),(0,-46,66)],3.5,black)
for z in [90,140,210,260]:box('Mast cable keeper','wiring',0,-19,z,22,6,3,dark)
# assembly export, compact mesh for interactive preview
assy=cq.Assembly(name='Module_06')
mesh=[]
for i,(n,g,s,c) in enumerate(parts):
    rgb=tuple(int(c[j:j+2],16)/255 for j in (1,3,5))
    assy.add(s,name=f'{i:03d}_{n}',color=cq.Color(*rgb))
    vs,fs=s.tessellate(2.5,.55)
    mesh.append(dict(n=n,g=g,c=c,v=[[round(a,2) for a in v.toTuple()] for v in vs],f=[list(f) for f in fs]))
assy.save(str(out/'Module_06_Sensor_Tower.step'))
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
print(len(parts),'solids',sum(len(m['f']) for m in mesh),'triangles')
