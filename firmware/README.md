# firmware — coming

Bench firmware for the NUCLEO-F072RB, based on Laurent Latorre's STM32 / FreeRTOS tutorials.

Planned for phase 2:
- SPI driver for the MCP4922 (VCMD on channel A);
- ADC reading of ISENSE (PA0) and VVL (PA1), conversion to mA and V, load impedance;
- ENABLE (PA9) and FAULT_IN (PA8) handling;
- watchdog: current ramps to zero within 200 ms without command frames.
