"""M08: packaging for bench DC distribution and physically separate PV demo."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from module_cad import Module
m=Module(); m.base(235,174)
m.shell("Dry DC box, open concept",220,160,61,(0,0,37),"#7893a4")
m.box("Actuator distribution mounting rail",(25,0,18),(128,66,4),"#667d87")
m.box("Covered main fuse holder",(-65,-36,31),(47,25,18),"#c6a363")
m.box("Master disconnect envelope",(-60,24,32),(45,37,22),"#b37644")
for y,n in [(-30,"CH1"),(0,"CH2"),(30,"auxiliary")]:
    m.box("Fused DC terminal "+n,(45,y,30),(40,18,13),"#3c5265")
m.box("Bus return shroud",(82,0,30),(22,89,17),"#45647b")
for x in (-78,-28,38,75):
    m.rod("Down-facing strain-relief envelope",(x,-89,27),(x,-77,27),7,"#314b58")
m.box("Separate solar demonstration base",(0,136,7),(192,93,8),"#657f8b")
m.box("PV support/stand",(0,145,36),(152,12,62),"#80979f")
m.box("PV panel envelope",(0,145,86),(160,83,7),"#224d73")
for x in range(-60,61,20):
    m.box("PV cell line",(x,145,89.6),(0.8,79,.2),"#7397b2")
m.box("Solar measurement board envelope",(-50,113,24),(36,37,5),"#28775f")
m.box("Separate demo load envelope",(53,113,25),(42,33,8),"#b78051")
m.write(D,"Module_08_Solar_and_Energy","Bench 12 V distribution and separate low-power solar demonstrator",[
"No PV or battery connection to the pump rail in v1. The bench DC source is external.",
"Dry covered distribution box; fuse/device sizing waits for measured current.",
"Panel and dry enclosure dimensions are provisional. No enclosure IP claim."])
