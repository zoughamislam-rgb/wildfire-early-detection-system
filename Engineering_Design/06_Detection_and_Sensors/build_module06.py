"""M06: removable sensor coupons; establish calibration before field claims."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from module_cad import Module
m=Module(); m.base(235,160)
m.box("Dry sensor bracket",(-67,29,48),(8,62,86),"#52748a")
m.box("Removable sensor PCB envelope",(-60,32,73),(3,44,34),"#2e826b")
m.rod("Optical head envelope",(-59,32,77),(-36,32,77),6,"#cc9246")
m.box("Splash shield roof",(-53,31,101),(58,60,3),"#7b939e")
m.box("Side shield",(-53,61,84),(58,3,34),"#7b939e")
m.box("Hydraulic saddle",(38,-21,15),(106,48,20),"#435864")
m.rod("Removable pressure-rated flow section",(-19,-21,40),(104,-21,40),7,"#3988a9",4)
m.rod("Inline sensor candidate envelope",(19,-21,40),(63,-21,40),20,"#506477",5)
m.box("Sensor signal connector",(40,-25,65),(23,17,13),"#c9a66a")
m.rod("Optional gauge tee envelope",(76,-21,40),(76,-21,75),7,"#9bb0b1",4)
m.rod("Low-range gauge envelope",(76,-34,80),(76,-13,80),17,"#839ba5")
m.rod("Gauge face",(76,-35,80),(76,-34,80),14,"#e3e2cd")
m.write(D,"Module_06_Detection_and_Sensors","Dry stimulus/sensor coupon + removable clean-water measurement spool",[
"Keep the optical PCB away from spray. It cannot localize a fire.",
"Check low-flow calibration, signal level and pressure rating before inline use.",
"The optional gauge, flow meter and optical board are schematic envelopes, not confirmed parts."])
