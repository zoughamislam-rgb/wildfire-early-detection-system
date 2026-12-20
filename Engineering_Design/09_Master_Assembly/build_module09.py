"""Integration GA: all eight actual STEP assemblies placed on a nominal bench.
Rows are layout zones, not hose lengths, hole patterns, or a verified installation."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from module_cad import Module, cq
DOMAINS=[
 ("01_Water_Inlet_Filtration",  -485, 185,"#5a92a5"),
 ("02_Transfer_Pump",          -130, 185,"#51859c"),
 ("03_Reservoir",               190, 185,"#54869e"),
 ("04_Intervention_Pump",       530, 170,"#d59359"),
 ("05_Valves_and_Nozzles",      545,-115,"#d8a25d"),
 ("06_Detection_and_Sensors",   180,-140,"#4d9a87"),
 ("07_Control_and_Drivers",    -125,-148,"#7d7ba5"),
 ("08_Solar_and_Energy",       -470,-169,"#5f809e"),
]
m=Module()
areas=[]
ready={}
for folder,_,_,_ in DOMAINS:
    files=list((D.parent/folder).glob("*.step"))
    assert len(files)==1,(folder,files)
    shape=cq.importers.importStep(str(files[0])).val()
    ready[folder]=(shape,shape.BoundingBox())
cols=[(0,7),(1,6),(2,5),(3,4)]
widths=[max(ready[DOMAINS[i][0]][1].xlen for i in col) for col in cols]
row_y=[max(ready[DOMAINS[i][0]][1].ylen for i in series) for series in [range(4),range(4,8)]]
xlist=[]
for c,w in enumerate(widths):
    xlist.append(sum(widths[:c])+c*35+w/2)
xcenter=(sum(widths)+3*35)/2
for i,(folder,_,_,color) in enumerate(DOMAINS):
    col=i if i<4 else 7-i
    x=xlist[col]-xcenter
    y=row_y[0]/2+20 if i<4 else -row_y[1]/2-20
    shape,bb=ready[folder]
    shift=(x-(bb.xmin+bb.xmax)/2,y-(bb.ymin+bb.ymax)/2,10-bb.zmin)
    shape=shape.translate(cq.Vector(*shift))
    b=shape.BoundingBox()
    for other,c in areas:
        assert max(c.xmin-b.xmax,b.xmin-c.xmax)>5 or max(c.ymin-b.ymax,b.ymin-c.ymax)>5,(folder,other)
    areas.append((folder,b))
    m.add(folder,shape,color)
x0=min(b.xmin for _,b in areas)-25; x1=max(b.xmax for _,b in areas)+25
y0=min(b.ymin for _,b in areas)-25; y1=max(b.ymax for _,b in areas)+25
m.box("Nominal integration bench; not a fabrication drawing",((x0+x1)/2,(y0+y1)/2,5),(x1-x0,y1-y0,10),"#b1c0c4")
print("Placement sizes mm:",[(n,round(b.xlen),round(b.ylen),round(b.zlen)) for n,b in areas],flush=True)
m.write(D,"Module_09_Master_Assembly","Eight module STEP models on a provisional shared bench envelope",[
"Wet route 01/02 → 03 → 04 → 06 optional measuring spool → 05.",
"Keep M07 control and M08 bench DC distribution dry and isolated from drips.",
"Modules relocated for clearance; no final mounting, hose routing or waterproofing claim."])
