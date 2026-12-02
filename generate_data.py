"""
Generiert realistische Messwerte für ein Condition-Monitoring-Szenario
(überwachter Motor) und schreibt sie in eine YAML-Datei.

Messgrößen:
  - timestamp  : Messzeitpunkt
  - vibration  : Vibration in mm/s
  - temperature: Temperatur in °C
  - rpm        : Drehzahl in U/min
  - current    : Stromaufnahme in A
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

import yaml

OUTPUT_FILE = Path("measurements.yaml")
NUM_MEASUREMENTS = 24


@dataclass(frozen=True)
class Measurement:
    timestamp: str
    vibration: float
    temperature: float
    rpm: float
    current: float


def _base_datetime() -> datetime:
    return datetime(2026, 1, 1, 6, 0, 0)


def _generate_measurement(index: int, base: datetime) -> Measurement:
    """Erzeugt einen einzelnen Messwert mit leichtem Rauschen."""
    ts = base + timedelta(hours=index)

    # Basiswerte mit leichtem Rauschen – simulierte Sensorwerte
    vibration = round(random.uniform(1.2, 3.8), 2)       # mm/s
    temperature = round(random.uniform(55.0, 78.0), 1)   # °C
    rpm = round(random.uniform(1480.0, 1520.0), 1)       # U/min
    current = round(random.uniform(4.5, 7.2), 2)         # A

    return Measurement(
        timestamp=ts.strftime("%Y-%m-%d %H:%M:%S"),
        vibration=vibration,
        temperature=temperature,
        rpm=rpm,
        current=current,
    )


def _generate_degraded_measurement(index: int, base: datetime) -> Measurement:
    """Erzeugt Messwerte mit abweichenden (verschlechterten) Bedingungen.

    Wird ab Index 18 aktiviert, um einen beginnenden Defekt zu simulieren.
    """
    ts = base + timedelta(hours=index)

    vibration = round(random.uniform(4.5, 7.0), 2)        # steigt
    temperature = round(random.uniform(80.0, 95.0), 1)    # steigt
    rpm = round(random.uniform(1420.0, 1460.0), 1)        # sinkt leicht
    current = round(random.uniform(7.5, 9.5), 2)          # steigt

    return Measurement(
        timestamp=ts.strftime("%Y-%m-%d %H:%M:%S"),
        vibration=vibration,
        temperature=temperature,
        rpm=rpm,
        current=current,
    )


def generate_measurements(count: int = NUM_MEASUREMENTS) -> list[Measurement]:
    """Erzeugt eine Liste von Messwerten.

    Die letzten ~25 % simulieren einen beginnenden Maschinendefekt,
    damit der Condition-Monitoring-Algorithmus etwas zu erkennen hat.
    """
    base = _base_datetime()
    degraded_start = int(count * 0.75)

    measurements: list[Measurement] = []
    for i in range(count):
        if i >= degraded_start:
            measurements.append(_generate_degraded_measurement(i, base))
        else:
            measurements.append(_generate_measurement(i, base))

    return measurements


def measurements_to_dict(measurements: list[Measurement]) -> list[dict]:
    """Konvertiert Messwerte in eine Liste von Dicts für YAML."""
    return [
        {
            "timestamp": m.timestamp,
            "vibration_mm_s": m.vibration,
            "temperature_c": m.temperature,
            "rpm": m.rpm,
            "current_a": m.current,
        }
        for m in measurements
    ]


def write_yaml(measurements: list[Measurement], path: Path = OUTPUT_FILE) -> None:
    """Schreibt Messwerte in eine YAML-Datei."""
    data = {
        "machine": "Induction Motor M-01",
        "location": "Production Line A",
        "sampling_interval_hours": 1,
        "measurements": measurements_to_dict(measurements),
    }

    with open(path, "w", encoding="utf-8") as fh:
        yaml.dump(data, fh, default_flow_style=False, sort_keys=False, allow_unicode=True)


def main() -> None:
    random.seed(42)  # Reproduzierbare Werte

    measurements = generate_measurements()
    write_yaml(measurements)
    print(f"{len(measurements)} Messwerte geschrieben nach {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
