<!-- catalog:start -->
# smart-home-simulator

| | |
|---|---|
| Repository | [PawelS12/smart-home-simulator](https://github.com/PawelS12/smart-home-simulator) (private) |
| Description | This project implements a Smart Home Simulator, written in C++, that models the interaction between sensors and actuators in a home environment. The program simulates environmental parameters such as temperature, humidity, light, motion, doors, windows, and pollution levels. |
| Category | Projects |
| Status | active |
| Language | C++ |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A C++ simulation of a smart home. Each room has its own environment (temperature, humidity, light, motion, doors, windows, pollution), sensors that observe it, and actuators such as heaters, lights, door locks, window motors, air purifiers, alarms and air conditioners that react to the sensors. The design is observer-based: a change in the environment propagates through the sensors to the actuators, and a logger records the state of every device. It builds with CMake. Next: it is the first project to adopt dev-workflow.
