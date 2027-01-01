# Preliminary PCB Bill of Materials (BOM)

**Project:** Three-Zone Autonomous Spraying System  
**Controller:** ESP32-WROOM-32  
**Status:** Preliminary — component selection and electrical specifications are not yet finalized.

## 1. Main Controller and Processing

| Component | Quantity | Status |
|---|---:|---|
| ESP32-WROOM-32 | 1 | Selected |
| ADS1115 ADC module | 1 | Selected |

## 2. Detection Sensors

| Component | Quantity | Status |
|---|---:|---|
| IR flame sensor modules | 3 | Selected — one per zone |
| MQ-2 smoke/gas sensor module | 1 | Selected |
| AMG8833 thermal array | 1 | Selected |
| SHT31 temperature/humidity sensor | 1 | Selected |

## 3. Water Monitoring

| Component | Quantity | Status |
|---|---:|---|
| YF-S201 flow sensor | 1 | Selected |
| Pre-treatment tank level sensor | TBD | Type not yet defined |
| Post-treatment tank level sensor | TBD | Type not yet defined |

## 4. Actuator Control

| Component | Quantity | Status |
|---|---:|---|
| Logic-level N-channel MOSFETs | 5 | To be selected |
| MOSFET gate resistors | 5 | Values TBD |
| MOSFET gate pull-down resistors | 5 | Values TBD |
| Flyback diodes | 5 | To be selected |
| Pump output connectors | 2 | Required |
| Solenoid valve output connectors | 3 | Required |

**Controlled actuators:**
- 1 transfer pump (pre-treatment tank to post-treatment tank).
- 1 main pump (post-treatment tank to watering system).
- 3 normally-closed solenoid valves (one per watering zone).

## 5. Power Management and Protection

| Component | Quantity | Status |
|---|---:|---|
| 12V power input connector | 1 | Required |
| 12V-to-5V DC-DC buck converter | 1 | To be selected |
| 5V-to-3.3V regulator | TBD | Depends on final power architecture |
| Reverse-polarity protection | 1 circuit | To be designed |
| Main fuse and holder | 1 | Rating TBD |
| Actuator fuses and holders | 5 | Ratings TBD |
| TVS protection | TBD | To be designed |
| Bulk capacitors | TBD | Values TBD |
| Decoupling capacitors | TBD | Values TBD |
| Power indicator LEDs | 2–3 | Required |

## 6. Connectors and Programming

| Component | Quantity | Status |
|---|---:|---|
| Flame sensor connectors | 3 | Required |
| MQ-2 connector | 1 | Required |
| AMG8833 connector | 1 | Required |
| SHT31 connector | 1 | Required |
| Flow sensor connector | 1 | Required |
| Tank-level sensor connectors | TBD | Pending sensor selection |
| I²C connectors | TBD | Required |
| ESP32 programming/debug connector | 1 | Required |
| Screw terminals | TBD | Required |
| PCB mounting holes | TBD | Required |

## 7. External Components Connected to the PCB

These components are part of the overall system but are not necessarily mounted directly on the PCB.

| Component | Quantity |
|---|---:|
| Pre-treatment tank | 1 |
| Post-treatment tank | 1 |
| Transfer pump | 1 |
| Main watering pump | 1 |
| Normally-closed solenoid valves | 3 |
| Water nozzles | 3 |
| YF-S201 flow sensor | 1 |
| Flame sensor modules | 3 |
| MQ-2 module | 1 |
| AMG8833 module | 1 |
| SHT31 module | 1 |
| Tank-level sensors | 2 (type TBD) |

## 8. Design Notes

- The system contains three independently controlled watering zones.
- Both tanks have separate level-monitoring sensors; their types and electrical interfaces are pending.
- Five actuator driver channels are required: two pumps and three solenoid valves.
- The ESP32 GPIO pins must not directly power pumps or solenoid valves.
- All MOSFETs, diodes, fuses, regulators and connectors must be selected according to the actual electrical ratings.
- Sensor signal voltages must be checked for compatibility with the ESP32 and ADS1115.
- The final PCB layout must account for separation between high-current actuator paths and low-voltage sensor signals.

**Document status:** Preliminary BOM — pending component verification, datasheet collection and electrical design.
