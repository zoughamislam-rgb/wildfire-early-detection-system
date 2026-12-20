"""Integration CAD, mm. Requires CadQuery 2.7 and approved M01–M08 STEP files.
Run in Engineering_Design/09_Complete_System or scratch/module09.
Hoses and harnesses are routing envelopes, not fabricated hoses or netlists.
"""
from pathlib import Path
import cadquery as cq
from cadquery import Vector
import json, math
out=Path(__file__).resolve().parent
root=out.parent
spec=[
('01','module01','Module_01_Water_Inlet_Filtration.step',(-750,-95,16)),
('02','module02','Module_02_Transfer_Pump.step',(-744.5,-440,9)),
('03','module03_bottle','Module_03_Reservoir.step',(-380,-115,6)),
('04','module04','Module_04_Intervention_Pump.step',(0,-130,9)),
('05','module05','Module_05_Valves_and_Nozzles.step',(0,290,3)),
('06','module06','Module_06_Sensor_Tower.step',(0,315,9)),
('07','module07','Module_07_Control_Electronics.step',(540,-170,4)),
('08','module08','Module_08_Solar_Energy.step',(540,230,3))]
assy=cq.Assembly(name='Wildfire_Prototype_Complete_System')
mesh=[]
def add(n,g,s,c,vis=True):
    rgb=tuple(int(c[j:j+2],16)/255 for j in (1,3,5))
    assy.add(s,name=n,color=cq.Color(*rgb))
    if vis:
        v,f=s.tessellate(3.5,.65)
        mesh.append(dict(g=g,c=c,v=[[round(q.x,1),round(q.y,1),round(q.z,1)] for q in v],f=[list(t) for t in f]))
def box(n,g,x,y,z,a,b,h,c):
    return add(n,g,cq.Workplane('XY').box(a,b,h).translate((x,y,z)).val(),c)
def path(n,g,pts,r,c,ri=0):
    # Segment envelope with rounded joints, optional bore in each straight leg. Not a bend-radius design.
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        a,b=Vector(*a),Vector(*b);d=b-a
        s=cq.Solid.makeCylinder(r,d.Length,a,d.normalized())
        if ri: s=s.cut(cq.Solid.makeCylinder(ri,d.Length,a,d.normalized()))
        add(f'{n}_leg{i}',g,s,c)
    for i,p in enumerate(pts[1:-1]):
        s=cq.Solid.makeSphere(r,Vector(*p),angleDegrees1=-90,angleDegrees2=90)
        if ri:s=s.cut(cq.Solid.makeSphere(ri,Vector(*p),angleDegrees1=-90,angleDegrees2=90))
        add(f'{n}_bend{i}',g,s,c)
# Reuse original colored STEP solids, without altering geometry.
for num,folder,fn,offset in spec:
    candidates=[root/folder/fn,*root.glob(f'{num}_*/{fn}')]
    src=next((p for p in candidates if p.is_file()),None)
    if src is None: raise FileNotFoundError(fn)
    a=cq.Assembly.load(str(src))
    loc=cq.Location(Vector(*offset))
    assy.add(a,loc=loc,name='M'+num)
    # The approved STEP contains lids; preview opens dry enclosures for inspection.
    # Use source STEP geometry rather than depend on unpublished mesh.json.
    for child in a.children:
        shape=child.obj.moved(child.loc).translate(offset)
        color=child.color.toTuple() if child.color else (.5,.5,.5,1)
        c='#'+''.join(f'{round(v*255):02x}' for v in color[:3])
        name=child.name.lower()
        if num in ('07','08') and ('lid' in name):
            # Keep lid in STEP but hide in default cutaway preview.
            group='L'+num
        else:group=num
        v,f=shape.tessellate(4,.75)
        mesh.append(dict(g=group,c=c,v=[[round(q.x,1),round(q.y,1),round(q.z,1)] for q in v],f=[list(t) for t in f]))
    print('Loaded',num,len(a.children),flush=True)
# Common chassis: two removable wet/dry plates and rails, drain through wet deck.
wet=cq.Workplane('XY').box(1230,1115,8).translate((-355,-72.5,-4))
wet=wet.faces('>Z').workplane(centerOption='CenterOfMass').pushPoints([(160,17.5)]).hole(48)
add('Wet deck with drain access','09',wet.val(),'#a6b6bc')
box('Dry removable deck','09',545,-72.5,-4,490,1115,8,'#b8c1c8')
for y in (-608,-140,463):
    box('Common transverse extrusion '+str(y),'09',-90,y,-28,1760,40,40,'#637984')
for x in (-950,240,320,770):
    box('Longitudinal rail '+str(x),'09',x,-72.5,-28,40,1115,40,'#637984')
for x in (-940,250,760):
    for y in (-600,455):
        box(f'Leg_{x}_{y}','09',x,y,-140,40,40,184,'#637984')
        box(f'Foot_{x}_{y}','09',x,y,-237,65,65,10,'#46525a')
# Dry splash barrier, keep electronics out of direct spray.
screen=cq.Workplane('XY').box(8,1100,250).translate((280,-72.5,125)).val()
# Separate grommeted routing slots; low openings require drip loops and splash baffles.
for y,w in [(-575,38),(-365,42),(-268,85),(35,40),(72,38)]:
    slot=cq.Workplane('XY').box(16,w,40).translate((280,y,20)).val()
    screen=screen.cut(slot)
add('Splash screen with harness slots','09',screen,'#c4d7db')
for y in (-560,0,420):box('Barrier support '+str(y),'09',280,y,20,48,30,40,'#677c83')
# Exact approved interface coordinate termini in assembly frame (nominal).
path('A_suction','H',[(-766,-225,76),(-766,-239,76),(-766,-259,64)],7,'#368fb9',5)
path('B_transfer','H',[(-723,-259,64),(-723,-239,76),(-723,-225,76)],7,'#387a9e',5)
path('C_filtered','H',[(-522,-30,327),(-502,-30,332),(-502,-71,332),(-525,-71,332)],7,'#368fb9',5)
path('D_suction','H',[(-199,-137,311),(-180,-155,285),(-180,-155,90),(-180,27,64),(-118,27,64)],7.3,'#326b91',5)
path('E_pressure','H',[(105,51,64),(105,75,64),(45,87,50),(0,108,25)],8,'#387a9e',5)
# Full-flow R bypass routed from M04 around rear and above open reservoir mouth;
# nozzle at y=-126 is on separate bridge, never sealed to neck.
path('R_bypass','H',[(196,-148,64),(220,-148,64),(220,-350,64),(-380,-350,64),(-380,-262,100),(-380,-262,335),(-380,-126,335),(-380,-126,310)],7,'#36a68f',5)
box('Return support upright','09',-380,-262,170,22,22,340,'#71868d')
box('Return support crossarm','09',-380,-196,345,18,145,12,'#71868d')
box('Return support foot','09',-380,-262,5,65,65,10,'#71868d')
# Downward drain through access (verify final hole/rail clearance), independent catch tray beneath.
path('Spill_drain','H',[(-195,-55,14),(-195,-55,-30),(-195,-55,-83)],15.5,'#7c9ba8',12.5)
catch=cq.Workplane('XY').box(330,265,135).faces('>Z').shell(-4).translate((-195,-55,-162))
add('Removable spill catch bin','09',catch.val(),'#7695a5')
# Cable harnesses: representative segregated routes, no literal pin wiring, no power conductor sizing implied.
path('M02_CH1','W',[(-744.5,-608,36),(-744.5,-575,15),(-685,-575,15),(340,-575,15),(340,0,15),(562,-17,29)],4,'#b35446')
path('M04_CH2','W',[(0,-325,36),(0,-365,15),(355,-365,15),(355,10,15),(600,-17,29)],4,'#b35446')
path('M05_valves','W',[(150,145,18),(245,145,18),(245,25,18),(370,25,18),(638,-17,29)],4,'#b35446')
path('M05_servo','W',[(205,220,18),(248,220,18),(248,45,18),(385,45,18),(700,-17,29)],5,'#b35446')
path('M06_sensor','S',[(25,204,29),(78,188,21),(250,188,21),(250,65,21),(400,65,21),(395,-17,29)],3,'#8e64b2')
path('M03_levels','S',[(-380,-115,330),(-410,-142,330),(-410,-142,23),(-410,-295,23),(260,-295,23),(415,80,23),(435,-17,29)],3,'#8e64b2')
path('M04_pressure','S',[(169,15,139),(190,15,105),(190,70,23),(420,80,23),(475,-17,29)],3,'#8e64b2')
path('M01_source_interlock','S',[(-990,-46,60),(-970,-46,20),(-970,-290,20),(-450,-290,20),(265,-290,20),(430,100,20),(515,-17,29)],3,'#8e64b2')
path('M08_5V','S',[(655,153,31),(655,105,20),(455,105,20),(345,105,20),(345,-350,20),(405,-323,29)],3,'#d69427')
path('External12V','W',[(850,180,28),(860,120,20),(810,-390,20),(455,-390,20),(455,-323,29)],5,'#a74e43')
# provision for clips, gland entry and strain relief at route boundaries
for x,y in [(-685,-575),(-410,-295),(245,145),(250,65),(340,-575),(355,-365),(385,45),(655,105),(345,-350),(455,-390)]:
    box(f'Cable_keeper_{x}_{y}','09',x,y,7,24,16,14,'#4e5960')
fn=out/'Module_09_Complete_System.step'
assy.export(str(fn))
print('STEP exported',fn.stat().st_size,flush=True)
re=cq.importers.importStep(str(fn)); assert re.val().isValid()
print('Valid STEP solids',len(re.solids().vals()),flush=True)
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
