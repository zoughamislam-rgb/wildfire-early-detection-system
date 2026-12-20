"""M04 EF1000-class design envelope, not vendor geometry."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from module_cad import Module
m=Module(); m.base(245,155)
m.box("Isolation cradle",(-15,0,10),(170,68,9),"#344c5b")
for x in (-82,42):
    for y in (-30,30):
        m.rod("Elastomer isolator",(x,y,13),(x,y,21),9,"#39434a")
        m.box("Pump foot",(x,y,23),(23,26,4),"#9eabad")
m.rod("Motor envelope",(-99,0,58),(35,0,58),30,"#466982")
m.rod("Motor end cap",(-105,0,58),(-99,0,58),29,"#263c4f")
m.box("Diaphragm head",(52,0,58),(46,70,72),"#486477")
m.box("Pressure switch envelope",(75,0,76),(16,42,37),"#2b3c47")
for y,c,n in [(-23,"#2586aa","D suction union"),(23,"#d78b3f","E discharge union")]:
    m.rod(n,(69,y,50),(104,y,50),8,c,4.5)
    m.rod("Hose clamp envelope",(97,y,50),(103,y,50),9,"#aab3b1",8)
m.box("Keyed power connector",(-99,-44,25),(30,20,17),"#bf9b59")
m.rod("Short harness envelope",(-96,-36,31),(-91,-8,48),3,"#373e46")
m.write(D,"Module_04_Intervention_Pump","M03 dry suction pickup → pressure pump → M05 nozzle feed",[
"Blue: D suction from vented bottle   •   Amber: E discharge to M05",
"Separate pump driver in M07; keep suction run short and measure installed flow.",
"Geometry is a packaging envelope. Fit, pressure ratings and startup current are unverified."])
