#!/usr/bin/env python3
"""Zero-dependency summary analysis for the BaroWatch 15-city pressure dataset."""

import csv
import pathlib
from collections import defaultdict

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"
SUMMARY_CSV = DATA_DIR / "barometric-pressure-sample-2026-12-19.csv"
TIMELINE_CSV = DATA_DIR / "barometric-pressure-timeline-2026-12-19.csv"


def main() -> int:
    with SUMMARY_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with TIMELINE_CSV.open(newline="", encoding="utf-8") as f:
        trows = list(csv.DictReader(f))

    total_drops = sum(int(r["drop_window_count"]) for r in rows)
    total_rebounds = sum(int(r["rebound_window_count"]) for r in rows)
    cities_with_drops = sum(1 for r in rows if int(r["drop_window_count"]) > 0)
    ranges = [float(r["range_pressure_msl_hpa"]) for r in rows if r["range_pressure_msl_hpa"]]

    print(f"Snapshot UTC: {rows[0]['snapshot_utc']}")
    print(f"Cities: {len(rows)} | 6-hourly timeline rows: {len(trows)}")
    print(f"Total 72h drop windows (>=4.5 hPa/6h): {total_drops} across {cities_with_drops}/{len(rows)} cities")
    print(f"Total rapid rebound windows: {total_rebounds}")
    print(f"Mean 72h MSL pressure range: {sum(ranges)/len(ranges):.2f} hPa (max {max(ranges):.2f}, min {min(ranges):.2f})")
    print()

    by_band = defaultdict(list)
    for r in rows:
        by_band[r["elevation_band"]].append(r)

    print("By elevation band:")
    for band in ["high_altitude_1000m_plus", "inland_150_999m", "coastal_lowland_lt150m"]:
        grp = by_band.get(band, [])
        if not grp:
            continue
        avg_elev = sum(float(r["elevation_m"]) for r in grp) / len(grp)
        avg_isa = sum(float(r["isa_baseline_surface_hpa"]) for r in grp) / len(grp)
        avg_rng = sum(float(r["range_pressure_msl_hpa"]) for r in grp) / len(grp)
        drops = sum(int(r["drop_window_count"]) for r in grp)
        rebounds = sum(int(r["rebound_window_count"]) for r in grp)
        print(
            f"  {band:26s} n={len(grp):2d} avg_elev={avg_elev:6.1f}m "
            f"avg_ISA={avg_isa:6.2f}hPa avg_72h_range={avg_rng:5.2f}hPa "
            f"drops={drops:2d} rebounds={rebounds:2d}"
        )

    print()
    print("Top cities by 72h MSL pressure range:")
    for r in sorted(rows, key=lambda x: float(x["range_pressure_msl_hpa"]), reverse=True)[:5]:
        print(
            f"  {r['city']}, {r['state_code']} ({r['country_code']}): "
            f"range={r['range_pressure_msl_hpa']} hPa, elev={r['elevation_m']}m, "
            f"ISA={r['isa_baseline_surface_hpa']} hPa, drops={r['drop_window_count']}, "
            f"peak_drop={r['peak_drop_6h_hpa'] or 'none'} hPa/6h"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
