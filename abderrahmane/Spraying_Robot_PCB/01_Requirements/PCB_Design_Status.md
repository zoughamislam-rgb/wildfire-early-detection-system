# PCB Design Status
**Project:** Autonomous Fire Detection and Selective Watering System  
**Controller:** ESP32-WROOM-32 Development Board  
**Status:** Preliminary component selection and architecture  
**Last updated:** 01 January 2027

---

## 1. System Architecture

The system consists of three independent detection and watering zones:

- Left zone
- Centre zone
- Right zone

### Water distribution

The system uses two reservoirs and two pumps:

1. Transfer pump: transfers water from the pre-treatment tank to the post-treatment tank.
2. Main pump: supplies water from the post-treatment tank to the watering system.

Three normally closed solenoid valves control the three watering zones independently.

### PCB actuator channels

The PCB must control five actuators:

| Actuator | Quantity |
|---|---:|
| Transfer pump | 1 |
| Main watering pump | 1 |
| Solenoid valves | 3 |
| **Total** | **5** |

---

## 2. Controller and Sensors

| Component | Quantity | Status |
|---|---:|---|
| ESP32-WROOM-32 development board | 1 | Selected |
| AMG8833 thermal array | 1 | Selected |
| SHT31 temperature/humidity sensor | 1 | Selected |
| ADS1115 ADC | 1 | Selected |
| IR flame sensor modules | 3 | Selected |
| MQ-2 smoke/gas sensor module | 1 | Selected |
| YF-S201 flow sensor | 1 | Selected |
| Vertical float switches, 18 mm type | 4 | Type selected; exact reference TBD |

### Float switch arrangement

Each reservoir will have two detection points:

- LOW: detects insufficient water.
- FULL: detects the maximum desired water level.

This gives four float switches in total.

The exact switch reference, contact configuration (NO/NC), and electrical ratings remain to be confirmed.

---

## 3. Actuator Switching Circuit

Five independent low-side MOSFET switching channels are required.

### MOSFETs

| Reference | Component | Quantity |
|---|---|---:|
| Q1–Q5 | IRLZ44N, N-channel MOSFET, TO-220 | 5 |

### Gate drivers

| Component | Quantity | Status |
|---|---:|---|
| TC4422CPA, single-channel MOSFET gate driver, DIP-8 | 5 | Proposed; verify availability and datasheet |

One driver is allocated to each MOSFET.

The driver allows the ESP32's 3.3 V logic signal to control the MOSFET using a suitable gate-drive voltage.

### Gate resistors

| Reference | Value | Quantity |
|---|---:|---:|
| R1–R5 | 220 Ω, ¼ W | 5 |
| R6–R10 | 10 kΩ, ¼ W | 5 |

- 220 Ω: series gate resistors.
- 10 kΩ: gate pull-down resistors.

### Flyback diodes

| Reference | Component | Quantity |
|---|---|---:|
| D1–D5 | 1N5822 Schottky diode, THT | 5 |

Allocated one per actuator switching channel.

Final suitability for the pump and valve loads must be verified against their inductive energy and operating currents.

### Gate-driver decoupling

| Reference | Value | Quantity |
|---|---|---:|
| C8–C12 | 100 nF, 50 V, THT ceramic | 5 |

One local bypass capacitor per TC4422 driver.

---

## 4. Power Supply

**Main supply:** 12 V DC battery (battery chemistry and maximum voltage TBD).

### DC-DC converter

| Component | Quantity | Status |
|---|---:|---|
| LM2596 adjustable buck converter module | 1 | Selected |

The converter provides the 5 V supply for the ESP32 development board and compatible peripherals.

The output must be adjusted and verified at 5.0 V before connecting the ESP32.

The onboard ESP32 regulator supplies 3.3 V to compatible sensors.

The pumps and solenoid valves use the 12 V supply directly.

The TC4422 drivers are intended to use the 12 V rail, subject to supply-transient verification.

### Power capacitors

| Reference | Value | Quantity |
|---|---|---:|
| C1 | 1000 µF / 25 V electrolytic | 1 |
| C2 | 470 µF / 16 V electrolytic | 1 |

C1: main 12 V rail stabilization.

C2: 5 V rail stabilization.

Additional sensor decoupling capacitors will be determined during schematic and PCB design.

---

## 5. Reverse-Polarity Protection

| Reference | Component | Quantity |
|---|---|---:|
| Q6 | IRF4905 P-channel MOSFET, TO-220 | 1 |
| R11 | 10 kΩ, ¼ W | 1 |
| D6 | BZX85C15, 15 V Zener diode | 1 |

These components are proposed for the battery reverse-polarity protection circuit.

The exact circuit topology, Zener orientation, gate voltage limits, and transient protection must be verified before manufacturing.

---

## 6. Sensor Signal Conditioning

### MQ-2

The MQ-2 module may operate at 5 V, while the ESP32 and ADS1115 inputs must remain within their configured voltage limits.

Proposed analog voltage divider:

| Reference | Value | Quantity |
|---|---:|---:|
| R12 | 10 kΩ | 1 |
| R13 | 20 kΩ | 1 |

The divider is provisional and must be checked against the actual MQ-2 module's maximum analog output.

### YF-S201

One three-pin connector is reserved:

- VCC
- GND
- SIGNAL

A 10 kΩ pull-up resistor is proposed if the sensor output is confirmed to be open-collector.

Exact signal conditioning remains TBD.

### IR flame sensors

Three three-pin connectors are reserved:

- VCC
- GND
- DO

The exact module output voltage and electrical interface must be confirmed before finalizing the input circuit.

### Float switches

Four two-pin connectors are reserved.

The input conditioning and NO/NC logic will be finalized after confirming the selected switch's contact configuration.

---

## 7. I²C Communication

The following components share one I²C bus:

- AMG8833
- SHT31
- ADS1115

Shared signals:

- SDA
- SCL
- 3.3 V
- GND

No additional I²C controller is required.

The breakout boards' I²C addresses, pull-up resistors, and voltage compatibility must be checked before finalizing the schematic.

---

## 8. PCB Connectors and External Connections

### Main power input

| Connector | Quantity |
|---|---:|
| XT60 battery input | 1 |

A main ON/OFF switch will be installed in series with the positive battery line.

The exact switch rating must be selected after calculating the system's maximum current.

### Actuator outputs

Five two-pin screw terminal connectors are reserved:

- Transfer pump
- Main watering pump
- Left valve
- Centre valve
- Right valve

### Other connections

Connectors will also be provided for:

- ESP32 development board
- LM2596 module input and output
- Three flame sensor modules
- MQ-2 module
- AMG8833
- SHT31
- ADS1115
- YF-S201
- Four float switches

Exact connector pitch, footprint, and pinout will be established in the schematic.

---

## 9. Protection Strategy

The current design includes:

- Individual MOSFET switching channels.
- Flyback suppression for inductive loads.
- Gate-driver decoupling.
- Reverse-polarity protection proposal.
- Power rail stabilization capacitors.
- External inline fuses on power cables.

**Important:** PCB-mounted fuses have been intentionally excluded. External fuses will be selected and installed on the cables near the power source.

---

## 10. Pending Verification

The following must be checked before the schematic is considered finalized:

1. TC4422CPA availability and manufacturer datasheet.
2. IRLZ44N gate-drive voltage and switching arrangement.
3. Pump startup and stall currents.
4. Solenoid valve coil current.
5. Flyback diode suitability for all five loads.
6. IRF4905 reverse-polarity circuit and gate protection.
7. MQ-2 analog output range.
8. YF-S201 output configuration.
9. IR flame module output voltage.
10. Float switch NO/NC configuration.
11. I²C breakout-board voltage and pull-up configuration.
12. Battery maximum voltage and power supply transient protection.
13. Connector current ratings and PCB trace widths.

---

## 11. Current Design Stage

**Completed:**
- Initial component selection.
- Sensor quantity allocation.
- Actuator channel allocation.
- Preliminary power architecture.
- Initial signal-conditioning proposals.
- PCB connector planning.

**Next stage:**
- Verify component datasheets.
- Finalize the electrical connections.
- Draw the complete schematic in KiCad.
- Assign footprints.
- Design PCB layout.
- Perform electrical and manufacturing checks.

**Note:** This document describes the preliminary design. Components and values marked provisional or pending verification must not be treated as manufacturing-approved selections.
