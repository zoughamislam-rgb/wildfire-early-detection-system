"""M07: dry controller assembly. Footprints are envelopes, not a PCB layout."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from module_cad import Module
m=Module(); m.base(229,169)
m.shell("Dry enclosure, lid removed for inspection",209,146,68,(0,0,39),"#849bad")
m.box("Logic carrier board",(-48,1,18),(85,105,2),"#2c7764")
m.box("ESP32-S3 DevKitC-1 envelope",(-63,0,27),(28,70,5),"#3e676e")
m.box("ESP32 antenna keepout marker",(-63,34,26),(22,12,2),"#d2b260")
m.box("Protected signal interface row",(-30,6,23),(13,86,11),"#a9a16f")
m.box("Power driver carrier board",(52,0,18),(75,105,2),"#366453")
for i,y in enumerate((-32,0,32),1):
    m.box(f"CH{i} driver envelope",(37,y,25),(28,24,12),"#3e4d59")
    m.box(f"CH{i} protected terminal",(75,y,25),(19,21,12),"#c9984c")
m.box("Dry-zone divider",(0,0,32),(3,121,43),"#80939d")
for x,n in [(-60,"Sensor input"),(45,"Actuator output"),(76,"Power in")]:
    m.rod(n+" strain relief",(x,-86,39),(x,-70,39),7,"#394c59")
m.box("Removable cover (offset view)",(133,19,60),(12,144,66),"#a6bcc5")
m.write(D,"Module_07_Control_and_Drivers","Logic and protected actuator drivers on separate carriers",[
"CH1 transfer pump   •   CH2 intervention pump   •   CH3 optional valve",
"M03 LOW/FULL + M06 digital and flow inputs; M08 supplies actuator and logic power.",
"ESP32 nodes never carry motor current. Verify protection, ground plan and antenna clearance."])
