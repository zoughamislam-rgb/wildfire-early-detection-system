"""M07: custom low-current controller PCB with replaceable power drivers. Nominal mm. Packaging concept only, NOT a PCB fabrication file."""
import cadquery as cq
from cadquery import Vector
from pathlib import Path
import json
out=Path(__file__).parent;parts=[]
steel='#9aaeb7'; shell='#596d78'; dark='#303c44'; pcb='#277e69'; blue='#337fa8'; black='#252e35'; brass='#b9a36c'; red='#c44845'; amber='#d4a14b'; grey='#a6b6ba'; white='#dce5e8'
def add(n,g,s,c):
    assert s.isValid(),n
    parts.append((n,g,s,c));return s
def box(n,g,x,y,z,a,b,h,c):
    return add(n,g,cq.Workplane('XY').box(a,b,h).translate((x,y,z)).val(),c)
def cyl(n,g,a,b,r,c,ri=0):
    A,B=Vector(*a),Vector(*b);d=B-A;s=cq.Solid.makeCylinder(r,d.Length,A,d.normalized())
    if ri:s=s.cut(cq.Solid.makeCylinder(ri,d.Length,A,d.normalized()))
    return add(n,g,s,c)
def wire(n,g,pts,r,c):
    for i,(a,b) in enumerate(zip(pts,pts[1:])):cyl(n+str(i),g,a,b,r,c)
    for i,p in enumerate(pts[1:-1]):add(n+' bend '+str(i),g,cq.Solid.makeSphere(r,Vector(*p)),c)
def standoffs(n,g,x,y,dx,dy,z=12):
    for a in [-dx/2,dx/2]:
        for b in [-dy/2,dy/2]:cyl(n+' standoff',g,(x+a,y+b,4),(x+a,y+b,z),2.8,brass)
def board(n,g,x,y,w,d,c=pcb,z=13):
    standoffs(n,g,x,y,w-8,d-8,z-1)
    box(n,g,x,y,z,w,d,2,c)
def terminal(n,g,x,y,z,pins,pitch=6):
    box(n,g,x,y,z,pins*pitch,10,10,blue)
    for i in range(pins):cyl(n+' screw',g,(x+(i-(pins-1)/2)*pitch,y,z+5),(x+(i-(pins-1)/2)*pitch,y,z+6),1.6,steel)
# enclosure 360 x 280 x 112 mm; raised by 4 chassis feet
box('Enclosure floor','case',0,0,2,360,280,4,shell)
for x in [-178,178]:box('Side wall','case',x,0,56,4,280,104,shell)
# cable gland and switch apertures in both end walls
for y,holes in [(-138,[(-135,25,7),(-85,25,6),(-30,70,8),(20,70,8),(105,70,11)]),(138,[(-145,25,7),(-105,25,7),(-65,25,7),(-25,25,7),(22,25,8),(60,25,8),(98,25,8),(135,25,8),(160,25,7)])]:
    sh=cq.Workplane('XY').box(352,4,104).translate((0,y,56)).val()
    for x,z,r in holes:sh=sh.cut(cq.Solid.makeCylinder(r,4,Vector(x,y-2,z),Vector(0,1,0)))
    add('Front wall' if y<0 else 'Rear wall','case',sh,shell)
for x in [-164,164]:
    for y in [-123,123]:
        box('Mounting flange','case',x,y,-2,26,24,4,steel)
        cyl('Chassis screw','case',(x,y,-4),(x,y,4),3,steel)
        cyl('Lid spacer','case',(x,y,4),(x,y,106),3.2,dark)
box('Removable lid','lid',0,0,110,360,280,4,steel)
for x in [-164,164]:
    for y in [-123,123]:cyl('Lid screw','lid',(x,y,112),(x,y,115),3.2,dark)
# Partition low height for air, separate cable entry routes
box('Nonconductive segregation partition','case',-10,0,37,4,252,66,dark)
# low-current carrier PCB. Component envelopes only.
board('Custom control carrier PCB','logic',-88,18,138,119)
# ESP32 socket rows, board and metal radio shield
for x in [-115,-89]:
    box('Removable ESP32 socket','logic',x,19,17,3,51,6,black)
    for y in range(-3,44,5):cyl('Socket pin','logic',(x,y,18),(x,y,22),.65,brass)
box('ESP32 DevKitC','logic',-102,19,23,28,56,2,black)
box('WROOM metal RF shield','logic',-102,27,26,16,19,4,steel)
box('Antenna keepout envelope','logic',-102,43,25,16,10,2,pcb)
box('Micro USB connector','logic',-102,-8,26,8,7,5,steel)
for x in [-114,-90]:box('ESP32 button','logic',x,-3,26,4,4,3,grey)
# PCA9685 PWM signal daughterboard; power separate
box('PCA9685 breakout PCB','pwm',-47,24,21,47,30,2,blue)
box('PCA9685 IC','pwm',-47,24,23,8,7,2,black)
for y in [15,21,27,33]:
    box('PWM header','pwm',-29,y,25,6,3,6,black)
    cyl('PWM signal pin','pwm',(-29,y,28),(-29,y,30),.8,brass)
box('I2C header','pwm',-66,15,24,5,13,4,black)
# carrier connector faces
for x,y,n,p in [(-123,70,'M06 sensor tower',6),(-77,70,'M03 low/full',4),(-37,70,'M04 pressure',3),(-123,-33,'Safety state inputs',5),(-78,-33,'Driver commands',5),(-39,-33,'Servo signal output',5)]:
    terminal(n,'logic',x,y,21,p,5)
for i in range(6):box('Pullup/protection component','logic',-137+i*9,-15,16,5,2.5,2,amber)
for x in [-124,-112,-100,-88,-76]:cyl('Rail decoupling cap','logic',(x,54,14),(x,54,22),2.5,black)
# separate regulator boards on logic bay
board('5V buck converter PCB','logicpower',-118,-85,58,33,blue)
box('Buck inductor','logicpower',-118,-85,19,15,15,10,black)
terminal('5V regulator IN','logicpower',-140,-85,19,2)
terminal('5V regulator OUT','logicpower',-96,-85,19,2)
board('3.3 V sensor regulator board','logicpower',-47,-85,46,30,pcb)
box('3.3V regulator','logicpower',-47,-85,18,12,9,7,black)
terminal('Sensor regulator connection','logicpower',-47,-96,19,3,5)
# DC contactor with auxiliary status and exposed protection terminal covers
box('Actuator DC contactor bracket','safety',63,-93,9,72,58,10,dark)
box('DC contactor envelope','safety',63,-93,40,58,49,52,black)
for x in [45,81]:
    cyl('Contactor power terminal','safety',(x,-93,66),(x,-93,72),5,brass)
    cyl('Contactor terminal nut','safety',(x,-93,72),(x,-93,75),7,steel)
box('Contactor auxiliary coil terminal','safety',63,-111,50,28,10,14,blue)
# 5 branch fuse holder blocks: two pumps, valves, servo, logic (logic upstream electrically)
for i,y in enumerate([-113,-98,-83,-68,-53]):
    box('Branch fuse base','fuses',135,y,14,58,13,20,dark)
    box('Replaceable fuse envelope','fuses',135,y,28,32,10,10,[red,red,amber,blue,amber][i])
    for x in [111,159]:cyl('Fuse terminal','fuses',(x,y,24),(x,y,28),2.5,brass)
# power drivers x 35,110 and two valves lower
for i,x in enumerate([37,112]):
    board('Pump driver CH'+str(i+1),'pumps',x,-25,58,43,pcb)
    terminal('Pump DC supply','pumps',x,-38,20,2)
    terminal('Pump output','pumps',x,-12,20,2)
    box('Power MOSFET heatsink envelope','pumps',x,-24,22,27,19,11,steel)
    for j in range(5):box('Heat sink fin','pumps',x-11+j*5,-24,31,2,20,8,steel)
for i,x in enumerate([34,95]):
    board('Solenoid driver CH'+str(i+3),'valves',x,35,44,29,pcb)
    box('Valve power transistor','valves',x,35,19,11,10,8,black)
    terminal('Valve output terminal','valves',x,45,20,2,5)
    box('Flyback diode envelope','valves',x-12,35,17,9,3,4,black)
# separate 6V supply and parallel servo connector block
board('6V high current BEC module','servo',107,90,92,46,blue)
box('BEC inductor','servo',97,90,25,24,24,20,black)
box('BEC power heatsink','servo',132,90,24,24,33,18,steel)
for j in range(4):box('BEC cooling fin','servo',123+j*6,90,36,2,32,6,steel)
terminal('6V BEC power input','servo',68,90,20,2)
terminal('6V BEC power output','servo',145,90,20,2)
terminal('Servo distribution','servo',24,99,20,4,6)
# ground terminal bar, separate heavy return direct to star
box('Ground bar mounting insulator','fuses',167,27,9,15,112,10,black)
box('Ground bar','fuses',167,27,17,10,104,6,brass)
for y in range(-18,74,15):cyl('Ground terminal screw','fuses',(167,y,20),(167,y,24),2.4,steel)
# front panel button assemblies with exterior mushroom and auxiliary blocks
for x,z,r,col,n in [(-30,70,8,blue,'Authorization button'),(20,70,8,amber,'Manual arm reset'),(105,70,11,red,'Emergency stop')]:
    cyl(n+' barrel','safety',(x,-152,z),(x,-132,z),r,dark)
    cyl(n+' panel nut','safety',(x,-143,z),(x,-140,z),r+3,steel)
    cyl(n+' head','safety',(x,-161,z),(x,-150,z),r+5,col)
    box(n+' contact block','safety',x,-124,z,2*r,13,2*r,black)
# front incoming bus and service connectors; rear sensor/actuator glands
for x,z,r in [(-135,25,7),(-85,25,6)]:
    cyl('Front cable gland','ports',(x,-153,z),(x,-136,z),r+2,black,r-2)
for x,z,r in [(-145,25,7),(-105,25,7),(-65,25,7),(-25,25,7),(22,25,8),(60,25,8),(98,25,8),(135,25,8),(160,25,7)]:
    cyl('Rear interface gland','ports',(x,136,z),(x,153,z),r+2,black,r-2)
# representative cable routing; all verified wiring per electrical design, not CAD segments
for i,(x,xx) in enumerate([(-145,-123),(-105,-77),(-65,-37),(-25,-123)]):
    wire('Sensor harness '+str(i),'wiring',[(x,136,25),(x,104,22),(xx,90,22),(xx,75,22)],1.5,black)
for i,(x,xx) in enumerate([(22,37),(60,112),(98,34),(135,95)]):
    wire('Actuator harness '+str(i),'wiring',[(x,137,25),(x,117,25),(xx,60,27),(xx,-12 if i<2 else 45,26)],2.0,red)
wire('Servo harness','wiring',[(160,137,25),(160,116,25),(145,90,25)],3,black)
wire('Logic PSU harness','wiring',[(-135,-136,25),(-135,-104,25),(-140,-85,25)],2,red)
wire('Main feed envelope','wiring',[(-85,-137,25),(-85,-119,25),(37,-119,25),(45,-93,74)],3.5,red)
# assemble
assy=cq.Assembly(name='Module_07');mesh=[]
for i,(n,g,s,c) in enumerate(parts):
    rgb=tuple(int(c[j:j+2],16)/255 for j in (1,3,5))
    assy.add(s,name=f'{i:03d}_{n}',color=cq.Color(*rgb))
    vs,fs=s.tessellate(2.5,.55);mesh.append(dict(n=n,g=g,c=c,v=[[round(a,2) for a in v.toTuple()] for v in vs],f=[list(f) for f in fs]))
assy.save(str(out/'Module_07_Control_Electronics.step'))
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
print(len(parts),'solids',sum(len(m['f']) for m in mesh),'triangles')
