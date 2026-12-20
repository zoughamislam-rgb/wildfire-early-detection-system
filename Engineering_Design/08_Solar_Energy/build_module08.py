"""M08 5 V / 2 W provisional solar demonstrator, protected 1S pack concept, separate external actuator supply. All dimensions mm; reference only."""
import cadquery as cq
from cadquery import Vector
from pathlib import Path
import json, math
out=Path(__file__).parent;parts=[]
steel='#a8bac5';dark='#35434b';shell='#647b85';pcb='#277e69';blue='#2b527d';black='#283239';white='#dce7eb';brass='#ba9c60';red='#c54944';orange='#d89a42';green='#2f9784'
def add(n,g,s,c):
 assert s.isValid(),n
 parts.append((n,g,s,c));return s
def box(n,g,x,y,z,a,b,h,c):
 return add(n,g,cq.Workplane('XY').box(a,b,h).translate((x,y,z)).val(),c)
def cyl(n,g,a,b,r,c,ri=0):
 a,b=Vector(*a),Vector(*b);d=b-a;s=cq.Solid.makeCylinder(r,d.Length,a,d.normalized())
 if ri:s=s.cut(cq.Solid.makeCylinder(ri,d.Length,a,d.normalized()))
 return add(n,g,s,c)
def cable(n,g,pts,r,c):
 for i,(a,b) in enumerate(zip(pts,pts[1:])):cyl(n+str(i),g,a,b,r,c)
 for i,p in enumerate(pts[1:-1]):add(n+' bend '+str(i),g,cq.Solid.makeSphere(r,Vector(*p)),c)
def board(n,g,x,y,w,d,c=pcb):
 for dx in [-w/2+4,w/2-4]:
  for dy in [-d/2+4,d/2-4]:cyl(n+' spacer',g,(x+dx,y+dy,9),(x+dx,y+dy,15),2,brass)
 box(n,g,x,y,16,w,d,2,c)
def term(n,g,x,y,z,pins,pitch=5):
 box(n,g,x,y,z,pins*pitch,8,8,green)
 for i in range(pins):cyl(n+' screw',g,(x+(i-(pins-1)/2)*pitch,y,z+4),(x+(i-(pins-1)/2)*pitch,y,z+5),1.3,steel)
# 440 x 240 mm removable support plate
base=cq.Workplane('XY').box(440,240,6).faces('>Z').workplane().pushPoints([(x,y) for x in [-205,205] for y in [-105,105]]).hole(6.5)
add('Shared chassis base','base',base.val(),steel)
for x in [-205,205]:
 for y in [-105,105]:
  cyl('M6 washer','base',(x,y,3),(x,y,4),7,steel,3)
  cyl('M6 bolt','base',(x,y,4),(x,y,9),4.5,dark)
# 200 x 100 frame tilted 25 degrees, coordinate pivot center
pivot=(-108,15,62);ang=25
def pbox(n,x,y,z,a,b,h,c):
 sh=cq.Workplane('XY').box(a,b,h).translate((x,y,z)).val().rotate(pivot,(pivot[0]+1,pivot[1],pivot[2]),ang)
 return add(n,'panel',sh,c)
pbox('PV panel backplate',-108,15,62,200,100,4,dark)
pbox('PV laminate',-108,15,65,190,90,2,blue)
for x in [-205,-11]:pbox('PV aluminum edge',x,15,65,5,100,7,steel)
for y in [-33,63]:pbox('PV aluminum edge',-108,y,65,190,4,7,steel)
# Cell grid illustrative; actual panel cell count unknown.
for x in [-184,-146,-108,-70,-32]:
 for y in [-10,40]:pbox('Illustrative PV cell',x,y,66.2,35,42,.7,'#274774')
for x in [-108-75,-108+75]:
 for y,z in [(-25,42),(55,79)]:
  box('Panel support foot','stand',x,y,7,28,26,8,dark)
  box('Fixed support post','stand',x,y,(z+11)/2,12,12,z-11,steel)
  cyl('Support fixing','stand',(x+10,y,11),(x+10,y,15),3,brass)
 # sloped support beam between rear/front posts
 cyl('Tilting side rail','stand',(x,-30,39),(x,60,81),5,dark)
# panel connector and cable
pbox('PV output junction',-108,45,57,30,18,7,black)
cable('PV lead','wiring',[(-108,45,65),(-108,80,20),(-25,80,15),(8,72,25)],2.3,black)
# power enclosure x=115 y=15, outer 190x160x68 (z 5..73)
box('Power enclosure floor','case',115,15,7,190,160,4,shell)
for x in [22,208]:
 sh=cq.Workplane('XY').box(4,160,60).translate((x,15,39)).val()
 if x==22:sh=sh.cut(cq.Solid.makeCylinder(5,4,Vector(20,72,25),Vector(1,0,0)))
 add('Case side wall','case',sh,shell)
for y in [-63,93]:
 sh=cq.Workplane('XY').box(182,4,60).translate((115,y,39)).val()
 if y==-63:
  for xx,zz,rr in [(73,32,5),(115,28,5),(175,28,5)]:sh=sh.cut(cq.Solid.makeCylinder(rr,4,Vector(xx,y-2,zz),Vector(0,1,0)))
 add('Case end wall','case',sh,shell)
for xx in [31,199]:
 for yy in [-53,83]:cyl('Enclosure mount spacer','case',(xx,yy,3),(xx,yy,5),5,dark)
box('Removable power lid','lid',115,15,71,190,160,4,steel)
for x in [31,199]:
 for y in [-53,83]:
  cyl('Lid mounting pillar','case',(x,y,9),(x,y,69),3,dark)
  cyl('Lid fixing screw','lid',(x,y,73),(x,y,76),2.6,brass)
# PV measurement board and charger
board('INA219 PV measurement PCB','monitor',54,64,41,28,blue)
box('INA219 IC','monitor',54,64,18,8,6,3,black)
box('Shunt resistor','monitor',54,71,19,13,5,3,white)
term('PV shunt terminal','monitor',54,53,21,2)
board('1S solar charger PCB','charger',121,64,49,32,pcb)
box('Charger IC','charger',121,65,19,9,7,4,black)
box('Charge current setting components','charger',115,58,18,13,3,2,orange)
term('Solar input and battery output','charger',121,75,22,4)
box('Thermistor connector','charger',140,53,21,8,5,6,white)
# Protected commercial pack envelope; no loose cells or DIY series/parallel shown
box('Protected 1S pack cradle','battery',65,0,12,76,52,6,dark)
box('Protected 1S pack envelope','battery',65,0,29,68,44,28,'#336e91')
box('Pack identification label','battery',65,0,43.3,48,29,.6,white)
for y in [-15,15]:box('Retaining strap','battery',65,y,45,72,6,3,dark)
box('Pack keyed connector','battery',100,0,25,9,8,7,white)
# regulator 5V, logic output interface fuse, source selector
board('5V regulated boost PCB','boost',153,13,63,35,blue)
box('Boost inductor','boost',148,13,23,17,17,11,dark)
box('Boost IC','boost',162,13,19,7,6,4,black)
term('Boost IN', 'boost',126,13,21,2)
term('Boost OUT','boost',178,13,21,2)
box('Logic fuse holder','protection',151,-35,17,45,18,16,dark)
box('Protected branch fuse','protection',151,-35,27,26,12,7,orange)
for x in [133,169]:cyl('Fuse terminal','protection',(x,-35,25),(x,-35,29),2.5,brass)
box('Source selector switching body','protection',73,-53,32,29,17,24,dark)
cyl('Source selector shaft','protection',(73,-75,32),(73,-61,32),5,steel)
cyl('Source selector knob','protection',(73,-84,32),(73,-75,32),11,black)
box('Logic output status indicator','protection',128,-61,45,13,4,6,green)
for x in [115,175]:cyl('5V interface gland','protection',(x,-77,28),(x,-61,28),7,black,3)
cyl('PV input gland','monitor',(7,72,25),(23,72,25),7,black,3)
# indicative low-current harness envelopes
cable('PV input cable','wiring',[(23,72,25),(40,72,25),(54,53,23),(77,53,22),(121,75,23)],1.5,red)
cable('Battery connector cable','wiring',[(100,0,25),(112,1,25),(112,50,23),(121,75,23)],1.5,red)
cable('Power path to boost','wiring',[(133,75,23),(165,61,23),(165,36,23),(126,13,23)],1.5,red)
cable('Boost to branch fuse','wiring',[(178,13,23),(190,-15,23),(169,-35,30)],1.5,red)
cable('Logic output harness','wiring',[(133,-35,30),(100,-35,28),(73,-44,31),(115,-61,28),(115,-77,28)],1.5,red)
# Independent MPPT experiment on separate removable tray, not tied to charger or battery
box('Independent MPPT test tray','experiment',-106,-82,7,190,50,8,dark)
box('Adjustable DC converter experiment envelope','experiment',-138,-82,18,80,39,3,pcb)
box('Converter inductor','experiment',-146,-82,27,21,21,16,black)
box('Converter heatsink','experiment',-118,-82,27,19,26,16,steel)
term('Test panel input','experiment',-172,-82,24,2)
term('Dummy load output','experiment',-105,-82,24,2)
box('Resistive test load heat-safe mount','experiment',-55,-82,15,39,36,7,steel)
box('Power resistor envelope','experiment',-55,-82,26,29,15,13,orange)
for x in [-71,-39]:cyl('Resistor terminal','experiment',(x,-82,23),(x,-82,29),2,brass)
# Detached external 12V current-limited supply silhouette -- not part of solar pack.
box('External 12V supply enclosure','external',340,15,29,185,105,50,dark)
box('External supply front panel','external',340,-39,29,185,4,50,shell)
box('Reference supply label','external',340,15,55,120,52,1,white)
for x,c in [(310,red),(330,black)]:cyl('External DC output terminal','external',(x,-50,25),(x,-41,25),5,c)
box('Supply display','external',370,-42,36,47,3,18,black)
# Export named assembly, mesh preview
assy=cq.Assembly(name='Module_08');mesh=[]
for i,(n,g,s,c) in enumerate(parts):
 rgb=tuple(int(c[j:j+2],16)/255 for j in (1,3,5))
 assy.add(s,name=f'{i:03d}_{n}',color=cq.Color(*rgb))
 vs,fs=s.tessellate(2.5,.55);mesh.append(dict(n=n,g=g,c=c,v=[[round(a,2) for a in v.toTuple()] for v in vs],f=[list(f) for f in fs]))
assy.save(str(out/'Module_08_Solar_Energy.step'))
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
print(len(parts),'solids',sum(len(m['f']) for m in mesh),'triangles')
