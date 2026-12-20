"""M05: one clean-water nozzle, conceptual pan mount; no automated targeting."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from module_cad import Module
m=Module(); m.base(205,145)
m.box("Valve cradle",(-64,0,13),(52,62,14),"#465c68")
m.rod("E inlet union",(-102,0,34),(-65,0,34),7,"#3785ae",4.4)
m.box("Normally closed valve body",(-60,0,36),(31,31,30),"#82979e")
m.box("Valve solenoid",(-56,0,60),(25,25,20),"#2b485a")
m.rod("F flexible hose segment",(-44,0,35),(-16,-27,61),5,"#327faa",3.5)
m.rod("F flexible hose segment",(-16,-27,61),(-5,0,94),5,"#327faa",3.5)
m.box("Position actuator envelope / no load-bearing", (30,0,29),(40,20,36.5),"#d08e46")
m.box("Bearing plate",(32,0,52),(70,65,7),"#5b7789")
m.rod("Supported pan pivot",(32,0,56),(32,0,87),12,"#465b67")
m.box("Rotating nozzle yoke",(32,0,87),(65,31,12),"#829aa4")
m.rod("Long rigid spray tube, model envelope",(-5,0,94),(132,0,94),6,"#3983a6",4)
m.rod("Replaceable G nozzle tip",(126,0,94),(147,0,94),9,"#dc9b41",4)
for y in (-24,24): m.box("Pan travel stop envelope",(59,y,60),(13,11,13),"#bc9553")
m.write(D,"Module_05_Valves_and_Nozzles","One low-pressure clean-water nozzle; manual or supervised pan",[
"E: feed from M04   •   F: controlled outlet   •   G: nozzle / catch zone",
"One real branch; additional zones remain simulated until the team validates the first.",
"Check hose slack, nozzle reaction, component pressure ratings and clear travel on the bench."])
