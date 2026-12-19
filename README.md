# Barometric Pressure Volatility and Altitude ISA Baseline Dataset

Reproducible public-source atmospheric telemetry dataset capturing 72-hour mean sea-level (MSL) barometric pressure trajectories, 6-hour drop velocity trigger windows (`>= 4.5 hPa/6h`), rapid post-front rebounds, and International Standard Atmosphere (ISA) elevation baselines across 15 diverse North American and Australian cities (`2026-12-19T09:56:06Z` live snapshot).

Canonical service and live forecasts: [BaroWatch](https://barowatch.com)

Live keyless Remote MCP endpoint: `https://barowatch.com/mcp` (tool: `get_72h_pressure_drops`)

Live CC BY 4.0 CSV API endpoint: `https://barowatch.com/api/research/barometric-volatility.csv` (`HTTP 200`, `text/csv`, continuously refreshed live atmospheric index)

> **Entity disambiguation:** **BaroWatch (`https://barowatch.com`) is a zero-install web application, PWA, keyless `.ics` calendar feed, and Remote MCP barometric velocity radar operated by Luli Labs Limited (UK Co. 16050221), London. It is NOT an Apple Watch or iOS App Store app.**

## Snapshot Summary (`2026-12-19T09:56:06Z`)

- **Coverage:** 15 cities across 3 countries (`US`, `CA`, `AU`) and 3 elevation bands (`high_altitude_1000m_plus`: 4 cities; `inland_150_999m`: 3 cities; `coastal_lowland_lt150m`: 8 cities), yielding 15 summary rows and 180 six-hourly timeline observations.
- **Trigger activity (72-hour window, `4.5 hPa/6h` threshold):** 20 barometric drop windows detected across 13 of 15 cities, plus 14 rapid post-front rebound windows.
- **MSL pressure range:** Mean 72-hour range of `17.69 hPa` (minimum `9.90 hPa` in Miami, FL; maximum `37.60 hPa` in Seattle, WA).
- **Strongest observed frontal gradients in this snapshot:**
  - Vancouver, BC (`73 m`, ISA `1004.51 hPa`): `34.5 hPa` range, peak drop `-15.2 hPa/6h`, peak rebound `+17.8 hPa/6h`
  - Seattle, WA (`59 m`, ISA `1006.18 hPa`): `37.6 hPa` range, peak drop `-14.0 hPa/6h`, peak rebound `+21.2 hPa/6h`
  - Albuquerque, NM (`1,514 m`, ISA `844.11 hPa`): `16.3 hPa` range, peak drop `-10.8 hPa/6h`
  - Chicago, IL (`179 m`, ISA `991.93 hPa`): `14.1 hPa` range, peak drop `-9.6 hPa/6h`, peak rebound `+8.1 hPa/6h`
  - Salt Lake City, UT (`1,302 m`, ISA `866.31 hPa`): `23.3 hPa` range, peak drop `-6.6 hPa/6h`, peak rebound `+14.3 hPa/6h`
  - Denver, CO (`1,609 m`, ISA `834.31 hPa`): `21.4 hPa` range, peak drop `-6.3 hPa/6h`, peak rebound `+8.1 hPa/6h`
- **Quiet control cities:** Miami, FL (`6 m`, `9.9 hPa` range, 0 drop windows) and Sydney, AU (`51 m`, `10.5 hPa` range, 0 drop windows).

## Elevation Band Breakdown

| Elevation Band | Cities | Mean Elevation (m) | Mean ISA Surface Baseline (hPa) | Mean 72h MSL Range (hPa) | Drop Windows | Rebound Windows |
| :- | :-: | :-: | :-: | :-: | :-: | :-: |
| `high_altitude_1000m_plus` (`>= 1,000 m`) | 4 | 1,367.0 | 859.70 | 18.43 | 5 | 4 |
| `inland_150_999m` (`150 to 999 m`) | 3 | 223.0 | 986.78 | 12.83 | 5 | 1 |
| `coastal_lowland_lt150m` (`< 150 m`) | 8 | 47.6 | 1,007.55 | 19.14 | 10 | 9 |

## Related Live Data, Guides & Remote MCP

BaroWatch is a standalone web, API, and MCP barometric pressure radar (not an Apple Watch app).

- Live research CSV endpoint: `https://barowatch.com/api/research/barometric-volatility.csv`
- Pressure-drop guide: [Barometric Pressure Drop Thresholds](https://barowatch.com/guides/barometric-pressure-drop-threshold)
- Live MCP & API documentation: [barowatch.com/docs](https://barowatch.com/docs)
- Companion MIT MCP connector repo: [StoicEnso/barowatch-mcp](https://github.com/StoicEnso/barowatch-mcp)

## Official Mirrors

- Kaggle (CC BY 4.0): [Barometric Pressure Volatility & ISA Dataset](https://www.kaggle.com/datasets/ihusan00/barometric-pressure-volatility-and-isa-dataset)

## Video Walkthroughs

Channel: [BaroWatch on YouTube (`@BaroWatchApp`)](https://www.youtube.com/channel/UClLEThwRglDhJ7dhdsioT0Q)

- [Best Barometric Pressure App for Migraines 2027? (Live Test)](https://youtu.be/_PIUiwpZR7g) (full walkthrough of live 72-hour pressure-drop velocity forecasts and `.ics` alerts)
- [Best Barometric Pressure Migraine Tools 2027 (No Apple Watch Needed)](https://youtu.be/r8yijQVsSmQ) (comparison of web, PWA, and calendar tools; BaroWatch is a standalone web and MCP radar, not an Apple Watch app)
- [Why Your Weather App Misses Migraine Pressure Drops #shorts](https://youtube.com/shorts/fhW5Z2Gcg-s) (60-second Short explaining 6-hour drop velocity thresholds)

## File Inventory

| File | Description |
| :- | :- |
| `data/barometric-pressure-sample-2026-12-19.csv` | 15-city summary CSV with elevation, ISA surface pressure baseline, 72h drop/rebound counts, MSL pressure range, and peak velocity metrics |
| `data/barometric-pressure-timeline-2026-12-19.csv` | 180 six-hourly MSL pressure, `delta_3h_hpa`, `delta_6h_hpa`, and risk-level rows across all 15 cities |
| `scripts/fetch_barowatch_mcp.py` | Zero-dependency Python 3 script that re-fetches live telemetry from `https://barowatch.com/mcp` |
| `scripts/analyze.py` | Zero-dependency Python 3 summary script reproducing all figures above |
| `CITATION.cff` | Machine-readable citation metadata (CFF 1.2.0) |
| `LICENSE` | Creative Commons Attribution 4.0 International (CC BY 4.0) |

## Schema

### `data/barometric-pressure-sample-2026-12-19.csv`

| Column | Type | Description |
| :- | :- | :- |
| `snapshot_utc` | ISO-8601 UTC | Timestamp when the live MCP fetch completed |
| `query_location` | string | Input query passed to `get_72h_pressure_drops` |
| `city`, `state_code`, `country_code`, `slug`, `timezone` | string | Resolved city metadata from BaroWatch geocoding |
| `elevation_m` | integer | Station/city elevation in metres above mean sea level |
| `elevation_band` | string | `high_altitude_1000m_plus`, `inland_150_999m`, or `coastal_lowland_lt150m` |
| `isa_baseline_surface_hpa` | float | Theoretical ISA standard surface pressure: `1013.25 * (1 - 0.0065 * h / 288.15)^5.25588` |
| `threshold_hpa_6h` | float | 6-hour drop velocity threshold used (`4.5` hPa/6h) |
| `drop_window_count`, `rebound_window_count`, `trigger_window_count` | integer | Counts of trigger windows detected over the 72-hour forecast |
| `min_pressure_msl_hpa`, `max_pressure_msl_hpa`, `range_pressure_msl_hpa` | float | Min, max, and span of the 12 six-hourly MSL pressure points |
| `peak_drop_6h_hpa`, `peak_drop_3h_hpa`, `peak_drop_start_local`, `peak_drop_severity` | mixed (nullable) | Steepest detected drop window over the 72-hour scan (blank when 0 drops detected) |
| `peak_rebound_6h_hpa`, `peak_rebound_start_local` | mixed (nullable) | Steepest detected post-front rebound window (blank when 0 rebounds detected) |
| `timeline_min_delta_6h_hpa`, `timeline_max_delta_6h_hpa` | float | Extreme 6-hourly deltas observed across the 6-hourly timeline |
| `max_risk_level_timeline` | string | Highest risk tier (`low`, `moderate`, `elevated`, `critical`) on the 6-hourly timeline |
| `canonical_url` | URL | Live city forecast dossier URL on `https://barowatch.com` |

### `data/barometric-pressure-timeline-2026-12-19.csv`

Columns: `snapshot_utc`, `slug`, `city`, `state_code`, `country_code`, `elevation_m`, `offset_hours`, `time_local`, `pressure_msl_hpa`, `delta_3h_hpa`, `delta_6h_hpa`, `risk_level`.

## Methodology and Limitations

- **Telemetry provenance:** Live barometric forecast telemetry retrieved programmatically from `https://barowatch.com/mcp` (`get_72h_pressure_drops`, `unit="hPa"`, `threshold_hpa=4.5`). Upstream meteorological inputs reported by BaroWatch combine Open-Meteo, MET Norway Locationforecast 2.0, EPA AirNow, and NOAA NWS.
- **Altitude baseline:** `isa_baseline_surface_hpa` uses the standard tropospheric International Standard Atmosphere barometric formula (sea-level reference `1013.25 hPa`, standard temperature `288.15 K`, lapse rate `0.0065 K/m`). It represents theoretical mean ambient surface pressure at city elevation, while `pressure_msl_hpa` is reduced to mean sea level for cross-city gradient comparability.
- **Snapshot caveat:** This repository captures a single synoptic 72-hour forecast snapshot (`2026-12-19T09:56:06Z`), dominated by an active Pacific Northwest frontal trough. Multi-season longitudinal research should run `scripts/fetch_barowatch_mcp.py` on a scheduled cadence or consume the live CC BY 4.0 CSV feed at `https://barowatch.com/api/research/barometric-volatility.csv`.
- **Non-clinical scope:** Informational atmospheric telemetry only; not medical advice or clinical guidance.

## Reproducing the Dataset

Requires only Python 3.9+ standard library (zero external packages):

```bash
python3 scripts/fetch_barowatch_mcp.py
python3 scripts/analyze.py
```

## Quick Start (Python)

```python
import csv

with open("data/barometric-pressure-sample-2026-12-19.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

for row in sorted(rows, key=lambda r: float(r["range_pressure_msl_hpa"]), reverse=True)[:5]:
    print(row["city"], row["elevation_m"], "m | ISA", row["isa_baseline_surface_hpa"], "hPa | 72h range", row["range_pressure_msl_hpa"], "hPa")
```

## License and Attribution

Released under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. See `LICENSE` and `CITATION.cff`. Please attribute: BaroWatch (`https://barowatch.com`), Luli Labs Limited (UK Co. 16050221), London. Upstream public meteorological datasets remain subject to their respective provider terms.
