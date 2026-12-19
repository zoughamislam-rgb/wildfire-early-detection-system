import cadquery as cq, json, math, os
from cadquery import Vector
from pathlib import Path
out=Path(__file__).parent
parts=[]
def add(name,group,shape,color):
    assert shape.isValid(),name
    parts.append((name,group,shape,color))
def box(name,g,x,y,z,dx,dy,dz,c):
    s=cq.Workplane('XY').box(dx,dy,dz).translate((x,y,z)).val()
    add(name,g,s,c);return s
def cyl(name,g,a,b,r,c,ri=0):
    a,b=Vector(*a),Vector(*b);d=b-a
    s=cq.Solid.makeCylinder(r,d.Length,a,d.normalized())
    if ri:s=s.cut(cq.Solid.makeCylinder(ri,d.Length,a,d.normalized()))
    add(name,g,s,c);return s
def hose(name,g,points,r=7,c='#368fb9'):
    # rigid conceptual hose envelope; individual straight sections, radiused junctions
    for i,(a,b) in enumerate(zip(points,points[1:])):
        cyl(f'{name}_{i+1}',g,a,b,r,c)
    for j,p in enumerate(points[1:-1]):
        add(f'{name}_bend_{j+1}',g,cq.Solid.makeSphere(r,Vector(*p)),c)
def barb(name,g,a,b,c='#b9a178'):
    a,b=Vector(*a),Vector(*b);d=(b-a).normalized()
    cyl(name,g,a.toTuple(),b.toTuple(),11,c,5)
    for i in [0.25,.5,.75]:
        p=a+(b-a)*i
        cyl(name+'_rib_'+str(i),g,p.toTuple(),(p+d*2).toTuple(),12,c,5)
# base, supports and mounting holes
base=cq.Workplane('XY').box(400,220,8)
for x in [-180,180]:
    for y in [-90,90]:base=base.faces('>Z').workplane().pushPoints([(x,y)]).hole(6)
add('Removable module baseplate','base',base.val(),'#8a9ca0')
for x in [-178,178]:
    for y in [-88,88]:box('Rubber foot','base',x,y,-10,22,22,12,'#424b50')
# source container, nominal envelope not volume claim
j=cq.Workplane('XY').box(120,180,225).edges('|Z').fillet(14).translate((-300,0,112.5))
add('External clean water container','source',j.val(),'#c5d7d7')
# handle as rounded ring
handle=cq.Workplane('XZ').center(-300,238).rect(76,34).rect(48,15).extrude(23,both=True).val()
add('Jerrycan handle','source',handle,'#8da6a9')
cyl('Fill cap','source',(-273,47,225),(-273,47,240),18,'#3d697c')
barb('Source outlet','source',(-240,-55,35),(-217,-55,35))
# inlet valve, strainer mounted low
hose('Source supply hose','inlet',[(-217,-55,35),(-202,-55,35),(-185,-55,60)])
box('Isolation valve body','valve',-159,-55,60,40,32,34,'#b9a178')
barb('Valve inlet','valve',(-191,-55,60),(-179,-55,60))
barb('Valve outlet','valve',(-139,-55,60),(-125,-55,60))
cyl('Valve stem','valve',(-159,-55,74),(-159,-55,90),5,'#a7a9a6')
box('Manual valve lever','valve',-147,-55,91,67,12,7,'#b85847')
hose('Isolation valve to strainer','inlet',[(-125,-55,60),(-112,-55,60)],7)
# 50 mesh strainer canister inline with removable bowl beneath center
cyl('Strainer head','strainer',(-112,-55,60),(-48,-55,60),15,'#394b53',6)
cyl('Strainer screen','screen',(-80,-55,16),(-80,-55,51),15,'#9aa7a6',10)
cyl('Strainer removable bowl','strainer',(-80,-55,8),(-80,-55,54),22,'#a8c5cc',18)
cyl('Strainer bowl base','strainer',(-80,-55,8),(-80,-55,12),22,'#7b9ca6')
barb('Strainer outlet','strainer',(-48,-55,60),(-31,-55,60))
hose('To transfer pump inlet','inlet',[(-31,-55,60),(-16,-55,60),(-16,-95,60),(-16,-112,60)],7)
barb('A - pump inlet connection','ports',(-16,-112,60),(-16,-130,60),'#368fb9')
# Fine filter on pressure side of pump, nominal slimline envelope
x=100;y=25; z0=16; top=294
cyl('Housing lower bowl shell','housing',(x,y,z0),(x,y,top),53,'#9fbac5',47)
cyl('Housing bottom','housing',(x,y,z0),(x,y,z0+8),53,'#779ca9')
for z in [28,42,56]:cyl('Housing grip ring','housing',(x,y,z),(x,y,z+5),55,'#829ca7',53)
cyl('Filter cartridge','cartridge',(x,y,28),(x,y,282),31,'#e4dfc7',12)
for z in [27,278]:cyl('Filter cartridge end cap','cartridge',(x,y,z),(x,y,z+5),32,'#eceae0',12)
cyl('Filter cap/head','head',(x,y,294),(x,y,326),59,'#355c7a')
cyl('Seal','head',(x,y,289),(x,y,294),52,'#354049',46)
# head ports / external interfaces
barb('Filter inlet','head',(x-75,y,311),(x-52,y,311))
barb('Filter outlet','head',(x+52,y,311),(x+75,y,311))
# pressure line returns from transfer pump at front; independent interface
barb('B - from pump outlet','ports',(27,-130,60),(27,-110,60),'#368fb9')
hose('Pump return to filter','pressure',[(27,-110,60),(27,-75,60),(27,-75,311),(27,25,311)],7)
hose('Filter to reservoir','pressure',[(175,25,311),(190,25,311),(190,65,311),(210,65,311)],7)
barb('C - reservoir outlet connection','ports',(210,65,311),(228,65,311),'#368fb9')
# support fixed on dry rear side with clearance for unscrewing bowl
box('Filter support upright','base',100,88,158,90,9,305,'#75878c')
box('Filter support top flange','base',100,60,330,120,72,8,'#75878c')
box('Filter support foot','base',100,78,8,125,55,8,'#75878c')
for xx in [56,144]:
    cyl('Mounting screw','base',(xx,82,12),(xx,82,20),5,'#c0c9c7')
# assembly and export
asm=cq.Assembly(name='Wildfire_module_01_inlet_and_filtration_CONCEPT')
mesh=[]
for i,(name,g,s,c) in enumerate(parts):
    rgb=tuple(int(c[j:j+2],16)/255 for j in [1,3,5])
    asm.add(s,name=f'{i+1:03d}_{name.replace(" ","_")}',color=cq.Color(*rgb))
    vs,fs=s.tessellate(2.8,0.35)
    mesh.append({'g':g,'c':c,'v':[[round(v.x,2),round(v.y,2),round(v.z,2)] for v in vs],'f':fs})
fn=out/'Module_01_Water_Inlet_Filtration.step'
asm.export(str(fn))
# verify actual STEP parses and every representative solid valid
loaded=cq.importers.importStep(str(fn))
assert loaded.val().isValid()
print('STEP verified:',len(loaded.val().Solids()),'solids,',fn.stat().st_size,'bytes')
(out/'mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
print('mesh bytes', (out/'mesh.json').stat().st_size)
