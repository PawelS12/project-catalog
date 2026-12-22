<!-- catalog:start -->
# smart-home-simulator

| | |
|---|---|
| Repository | [PawelS12/smart-home-simulator](https://github.com/PawelS12/smart-home-simulator) (private) |
| Description | Smart home simulation in C++: rooms with sensors and actuators (heating, lights, locks, windows, alarms) that react to a changing environment. |
| Category | Projects |
| Status | active |
| Language | C++ |
| Years | 2025–now |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A C++ simulation of a smart home. Each room has its own environment (temperature, humidity, light, motion, doors, windows, pollution), sensors that observe it, and actuators such as heaters, lights, door locks, window motors, air purifiers, alarms and air conditioners that react to the sensors. The design is observer-based: a change in the environment propagates through the sensors to the actuators, and a logger records the state of every device. It builds with CMake. Next: it will adopt dev-workflow.
