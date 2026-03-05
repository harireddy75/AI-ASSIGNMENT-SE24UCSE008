"""
AQI Simple Reflex Agent
=======================
Reads pollutant concentrations from a CSV sensor file and computes the
Air Quality Index (AQI) using CPCB India breakpoints.

Architecture (Simple Reflex Agent):
    Percept (file) --> Parser --> AQI Calculator --> Rule Engine --> Output

Designed for scalability:
    - Swap FileReader for API/stream reader without touching other modules.
    - Upgrade RuleEngine to model-based agent in later iterations.
    - Add new pollutants by updating aqi_breakpoints.json only.
"""

import csv
import json
import os
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------

@dataclass
class SensorReading:
    timestamp: str
    station_id: str
    city: str
    pollutants: dict  # {"PM2.5": 185.3, "PM10": 312.4, ...}


@dataclass
class AQIResult:
    timestamp: str
    station_id: str
    city: str
    sub_indices: dict
    aqi: int
    dominant_pollutant: str
    category: str
    health_message: str
    raw_readings: dict


# ---------------------------------------------------------------------------
# File Reader (Percept source — swappable)
# ---------------------------------------------------------------------------

class FileReader:
    """Reads sensor data from CSV. Replace this class for live API or DB source."""

    POLLUTANT_COLS = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3", "NH3"]

    def __init__(self, filepath: str):
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Sensor data file not found: {filepath}")
        self.filepath = filepath

    def read(self) -> list[SensorReading]:
        readings = []
        with open(self.filepath, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                pollutants = {}
                for col in self.POLLUTANT_COLS:
                    if col in row and row[col].strip():
                        try:
                            pollutants[col] = float(row[col])
                        except ValueError:
                            pass
                readings.append(SensorReading(
                    timestamp=row.get("timestamp", ""),
                    station_id=row.get("station_id", ""),
                    city=row.get("city", ""),
                    pollutants=pollutants
                ))
        return readings


# ---------------------------------------------------------------------------
# AQI Calculator
# ---------------------------------------------------------------------------

class AQICalculator:
    """Computes sub-index for each pollutant using CPCB breakpoint table."""

    def __init__(self, breakpoints_file: str):
        with open(breakpoints_file) as f:
            data = json.load(f)
        self.breakpoints = data["breakpoints"]
        self.categories = data["aqi_categories"]

    def _sub_index(self, pollutant: str, concentration: float) -> Optional[float]:
        if pollutant not in self.breakpoints:
            return None
        for bp in self.breakpoints[pollutant]["bp"]:
            if bp["BPLo"] <= concentration <= bp["BPHi"]:
                sub = ((bp["IHi"] - bp["ILo"]) / (bp["BPHi"] - bp["BPLo"])) * \
                      (concentration - bp["BPLo"]) + bp["ILo"]
                return round(sub, 2)
        return None  # out of range

    def compute(self, reading: SensorReading) -> dict:
        sub_indices = {}
        for pollutant, concentration in reading.pollutants.items():
            si = self._sub_index(pollutant, concentration)
            if si is not None:
                sub_indices[pollutant] = si
        return sub_indices

    def get_category(self, aqi: int) -> dict:
        for cat in self.categories:
            lo, hi = cat["range"]
            if lo <= aqi <= hi:
                return cat
        return {"category": "Off-scale", "health": "Concentration exceeds measurement range.", "color": "#000000"}


# ---------------------------------------------------------------------------
# Rule Engine (Condition-Action rules — simple reflex)
# ---------------------------------------------------------------------------

class RuleEngine:
    """
    IF sub_indices computed THEN AQI = MAX(sub_indices).
    Extensible: add rules for missing sensors, averaging windows, alerts.
    """

    def evaluate(self, reading: SensorReading, sub_indices: dict, calc: AQICalculator) -> AQIResult:
        if not sub_indices:
            return AQIResult(
                timestamp=reading.timestamp, station_id=reading.station_id,
                city=reading.city, sub_indices={}, aqi=-1,
                dominant_pollutant="N/A", category="Insufficient Data",
                health_message="Not enough pollutant readings to compute AQI.",
                raw_readings=reading.pollutants
            )

        aqi = int(max(sub_indices.values()))
        dominant = max(sub_indices, key=sub_indices.get)
        cat = calc.get_category(aqi)

        return AQIResult(
            timestamp=reading.timestamp,
            station_id=reading.station_id,
            city=reading.city,
            sub_indices=sub_indices,
            aqi=aqi,
            dominant_pollutant=dominant,
            category=cat["category"],
            health_message=cat["health"],
            raw_readings=reading.pollutants
        )


# ---------------------------------------------------------------------------
# Output Module
# ---------------------------------------------------------------------------

class OutputModule:
    """Prints AQI results; extendable to write CSV, push to dashboard, etc."""

    SEPARATOR = "─" * 60

    def display(self, result: AQIResult):
        print(self.SEPARATOR)
        print(f"  📍 {result.city} | Station: {result.station_id}")
        print(f"  🕐 {result.timestamp}")
        print(f"  AQI : {result.aqi}  ──  {result.category}")
        print(f"  ⚠️  {result.health_message}")
        print(f"  Dominant pollutant: {result.dominant_pollutant}")
        print(f"  Sub-indices: { {k: v for k, v in sorted(result.sub_indices.items(), key=lambda x: -x[1])} }")

    def display_summary(self, results: list[AQIResult]):
        print("\n" + "═" * 60)
        print("  AQI SUMMARY REPORT")
        print("═" * 60)
        cities = {}
        for r in results:
            if r.city not in cities:
                cities[r.city] = []
            cities[r.city].append(r.aqi)

        for city, aqis in cities.items():
            valid = [a for a in aqis if a > 0]
            if valid:
                print(f"  {city:<15} | Avg AQI: {int(sum(valid)/len(valid)):>4} | "
                      f"Max: {max(valid):>4} | Min: {min(valid):>4} | Readings: {len(valid)}")
        print("═" * 60 + "\n")


# ---------------------------------------------------------------------------
# AQI Reflex Agent — orchestrator
# ---------------------------------------------------------------------------

class AQIReflexAgent:
    """
    Simple reflex agent: reads environment (file) → perceives → acts (outputs AQI).
    No internal state. Each reading is processed independently.
    """

    def __init__(self, sensor_file: str, breakpoints_file: str):
        self.reader = FileReader(sensor_file)
        self.calculator = AQICalculator(breakpoints_file)
        self.rule_engine = RuleEngine()
        self.output = OutputModule()

    def run(self, verbose: bool = True) -> list[AQIResult]:
        readings = self.reader.read()
        results = []

        print(f"\n🤖 AQI Reflex Agent started — processing {len(readings)} sensor readings...\n")

        for reading in readings:
            sub_indices = self.calculator.compute(reading)
            result = self.rule_engine.evaluate(reading, sub_indices, self.calculator)
            results.append(result)
            if verbose:
                self.output.display(result)

        self.output.display_summary(results)
        return results


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    BASE = os.path.dirname(__file__)
    sensor_file = os.path.join(BASE, "data", "sensor_data.csv")
    breakpoints_file = os.path.join(BASE, "data", "aqi_breakpoints.json")

    agent = AQIReflexAgent(sensor_file, breakpoints_file)
    agent.run(verbose=True)
