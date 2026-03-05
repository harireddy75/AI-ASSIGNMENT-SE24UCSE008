# Assignment 2 — Simple Reflex Agent: AQI Calculator

**Course:** Artificial Intelligence  
**Type:** Team Assignment  
**Deadline:** 3rd March 2026

---

## Overview

A **Simple Reflex Agent** that reads air quality sensor data from a CSV file and computes the **Air Quality Index (AQI)** for one or more monitoring stations using the **CPCB India standard**.

The agent uses condition-action rules: for each sensor reading, it computes sub-indices per pollutant, takes the maximum as the AQI, and maps it to a health category — with no internal memory or state.

---

## Files

```
assignment2_aqi_agent/
├── aqi_agent.py              # Main agent (FileReader, Calculator, RuleEngine, Output)
├── README.md                 # This file
└── data/
    ├── sensor_data.csv       # Sample sensor readings (4 cities, hourly)
    └── aqi_breakpoints.json  # CPCB pollutant breakpoint table
```

---

## Agent Architecture

```
┌──────────────────────────────────────────────────────┐
│                 AQI REFLEX AGENT                     │
│                                                      │
│  [sensor_data.csv]                                   │
│         │                                            │
│         ▼                                            │
│   FileReader.read()  ──▶  SensorReading objects      │
│         │                                            │
│         ▼                                            │
│   AQICalculator.compute()                            │
│   Sub-index = [(IHi-ILo)/(BPHi-BPLo)]×(Cp-BPLo)+ILo│
│   per pollutant: PM2.5, PM10, NO2, SO2, CO, O3, NH3  │
│         │                                            │
│         ▼                                            │
│   RuleEngine.evaluate()                              │
│   AQI = MAX(sub-indices)                             │
│   Category lookup → health message                   │
│         │                                            │
│         ▼                                            │
│   OutputModule.display()  ──▶  Console / Report      │
└──────────────────────────────────────────────────────┘
```

---

## AQI Formula (CPCB Standard)

For each pollutant **p**:

```
Sub-index(p) = [(IHi - ILo) / (BPHi - BPLo)] × (Cp - BPLo) + ILo
```

Where:
- `Cp` = measured concentration
- `BPLo`, `BPHi` = lower and upper breakpoint concentrations
- `ILo`, `IHi` = lower and upper AQI index values for that range

**AQI = MAX(all sub-indices)**

| AQI Range | Category               | Health Impact |
|-----------|------------------------|---------------|
| 0–50      | Good                   | Minimal impact |
| 51–100    | Satisfactory           | Minor discomfort |
| 101–200   | Moderately Polluted    | Breathing issues for sensitive groups |
| 201–300   | Poor                   | Discomfort for most |
| 301–400   | Very Poor              | Respiratory illness risk |
| 401–500   | Severe                 | Serious health impact |

---

## How to Run

```bash
cd assignment2_aqi_agent
python aqi_agent.py
```

**Requirements:** Python 3.10+ · No external libraries (uses only `csv`, `json`, `os`)

---

## Sample Output

```
🤖 AQI Reflex Agent started — processing 56 sensor readings...

──────────────────────────────────────────────────────────────
  📍 Delhi | Station: ST001
  🕐 2026-01-01 08:00
  AQI : 301  ──  Very Poor
  ⚠️  Respiratory illness on prolonged exposure.
  Dominant pollutant: PM10
```

---

## Scalability Notes

This agent is designed for incremental complexity:

| Future Iteration | Change Required |
|-----------------|-----------------|
| Live API source | Replace `FileReader` only |
| Model-based agent | Extend `RuleEngine` with state memory |
| New pollutants | Add entry to `aqi_breakpoints.json` |
| Alert system | Add `AlertModule` after `RuleEngine` |
| Web dashboard | Wrap `AQIReflexAgent.run()` in a Flask route |

---

## References

- CPCB India AQI Manual: https://cpcb.nic.in/
- *Calculating AQI Tutorial* (course resource)
- Russell & Norvig, *AI: A Modern Approach*, Ch. 2 (Agents)
