#!/usr/bin/env python3
"""Fetch live 72-hour barometric telemetry from the BaroWatch Remote MCP server.

Zero-dependency Python 3 script. Queries https://barowatch.com/mcp
(tool: get_72h_pressure_drops) across 15 diverse North American and Australian
high-altitude, inland, and coastal cities, computes the ISA standard surface
pressure baseline from elevation, and writes:
  - data/barometric-pressure-sample-2026-12-19.csv (15-city summary + trigger stats)
  - data/barometric-pressure-timeline-2026-12-19.csv (6-hourly MSL timeline)

Usage:
  python3 scripts/fetch_barowatch_mcp.py
  python3 scripts/fetch_barowatch_mcp.py --date 2026-12-19 --threshold 4.5
"""

import argparse
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

MCP_URL = "https://barowatch.com/mcp"

CITIES = [
    "Denver, CO",
    "Albuquerque, NM",
    "Salt Lake City, UT",
    "Calgary, AB",
    "Boston, MA",
    "Seattle, WA",
    "Chicago, IL",
    "New York, NY",
    "Miami, FL",
    "Austin, TX",
    "Phoenix, AZ",
    "Vancouver, BC",
    "Toronto, ON",
    "Sydney, AU",
    "Melbourne, AU",
]

SUMMARY_FIELDS = [
    "snapshot_utc",
    "query_location",
    "city",
    "state_code",
    "country_code",
    "slug",
    "timezone",
    "elevation_m",
    "elevation_band",
    "isa_baseline_surface_hpa",
    "threshold_hpa_6h",
    "drop_window_count",
    "rebound_window_count",
    "trigger_window_count",
    "min_pressure_msl_hpa",
    "max_pressure_msl_hpa",
    "range_pressure_msl_hpa",
    "peak_drop_6h_hpa",
    "peak_drop_3h_hpa",
    "peak_drop_start_local",
    "peak_drop_severity",
    "peak_rebound_6h_hpa",
    "peak_rebound_start_local",
    "timeline_min_delta_6h_hpa",
    "timeline_max_delta_6h_hpa",
    "max_risk_level_timeline",
    "canonical_url",
]

TIMELINE_FIELDS = [
    "snapshot_utc",
    "slug",
    "city",
    "state_code",
    "country_code",
    "elevation_m",
    "offset_hours",
    "time_local",
    "pressure_msl_hpa",
    "delta_3h_hpa",
    "delta_6h_hpa",
    "risk_level",
]

RISK_ORDER = {"low": 0, "moderate": 1, "elevated": 2, "critical": 3}


def isa_pressure_hpa(elevation_m: float) -> float:
    """Compute International Standard Atmosphere (ISA) pressure at elevation (hPa)."""
    base = 1.0 - (0.0065 * float(elevation_m)) / 288.15
    if base <= 0:
        return 0.0
    return round(1013.25 * (base ** 5.25588), 2)


def classify_elevation(elevation_m: float) -> str:
    if elevation_m >= 1000:
        return "high_altitude_1000m_plus"
    if elevation_m >= 150:
        return "inland_150_999m"
    return "coastal_lowland_lt150m"


def call_mcp_72h(location: str, threshold_hpa: float, req_id: int) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {
            "name": "get_72h_pressure_drops",
            "arguments": {
                "location": location,
                "threshold_hpa": threshold_hpa,
                "unit": "hPa",
            },
        },
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "barometric-pressure-volatility-dataset/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    if "error" in raw:
        raise RuntimeError(f"MCP error for {location}: {raw['error']}")
    result = raw.get("result", {})
    if result.get("isError"):
        raise RuntimeError(f"Tool error for {location}: {result.get('content')}")
    return result["structuredContent"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch BaroWatch MCP 72h pressure telemetry.")
    parser.add_argument("--date", default="2026-12-19", help="Date suffix for CSV files (YYYY-MM-DD).")
    parser.add_argument("--threshold", type=float, default=4.5, help="6-hour drop threshold in hPa.")
    parser.add_argument("--out-dir", default="data", help="Output directory for CSV files.")
    args = parser.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    snapshot_utc = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    summary_rows = []
    timeline_rows = []

    for idx, city_query in enumerate(CITIES, start=1):
        try:
            sc = call_mcp_72h(city_query, args.threshold, idx)
        except (urllib.error.URLError, RuntimeError, KeyError) as exc:
            print(f"[ERROR] {city_query}: {exc}", file=sys.stderr)
            return 1

        loc = sc["resolved_location"]
        windows = sc.get("trigger_windows", [])
        timeline = sc.get("six_hourly_timeline", [])

        drops = [w for w in windows if w.get("type") == "drop"]
        rebounds = [w for w in windows if w.get("type") == "rebound"]

        pressures = [float(p["pressure_msl_hpa"]) for p in timeline if p.get("pressure_msl_hpa") is not None]
        d6_vals = [float(p["delta_6h_hpa"]) for p in timeline if p.get("delta_6h_hpa") is not None]

        peak_drop = min(drops, key=lambda w: float(w["peak_delta_6h_hpa"]), default=None)
        peak_rebound = max(rebounds, key=lambda w: float(w["peak_delta_6h_hpa"]), default=None)

        max_risk = "low"
        for p in timeline:
            lvl = str(p.get("risk_level", "low")).lower()
            if RISK_ORDER.get(lvl, -1) > RISK_ORDER.get(max_risk, -1):
                max_risk = lvl

        elev = loc.get("elevation_m", 0)
        slug = loc.get("slug", "")
        summary_rows.append(
            {
                "snapshot_utc": snapshot_utc,
                "query_location": city_query,
                "city": loc.get("name", ""),
                "state_code": loc.get("state_code", ""),
                "country_code": loc.get("country", ""),
                "slug": slug,
                "timezone": loc.get("timezone", ""),
                "elevation_m": elev,
                "elevation_band": classify_elevation(elev),
                "isa_baseline_surface_hpa": isa_pressure_hpa(elev),
                "threshold_hpa_6h": sc.get("threshold_hpa", args.threshold),
                "drop_window_count": len(drops),
                "rebound_window_count": len(rebounds),
                "trigger_window_count": len(windows),
                "min_pressure_msl_hpa": round(min(pressures), 2) if pressures else "",
                "max_pressure_msl_hpa": round(max(pressures), 2) if pressures else "",
                "range_pressure_msl_hpa": round(max(pressures) - min(pressures), 2) if pressures else "",
                "peak_drop_6h_hpa": peak_drop["peak_delta_6h_hpa"] if peak_drop else "",
                "peak_drop_3h_hpa": peak_drop.get("peak_delta_3h_hpa", "") if peak_drop else "",
                "peak_drop_start_local": peak_drop.get("start_local", "") if peak_drop else "",
                "peak_drop_severity": peak_drop.get("severity", "") if peak_drop else "",
                "peak_rebound_6h_hpa": peak_rebound["peak_delta_6h_hpa"] if peak_rebound else "",
                "peak_rebound_start_local": peak_rebound.get("start_local", "") if peak_rebound else "",
                "timeline_min_delta_6h_hpa": round(min(d6_vals), 2) if d6_vals else "",
                "timeline_max_delta_6h_hpa": round(max(d6_vals), 2) if d6_vals else "",
                "max_risk_level_timeline": max_risk,
                "canonical_url": f"https://barowatch.com/forecast/{slug}" if slug else "https://barowatch.com",
            }
        )

        for p in timeline:
            timeline_rows.append(
                {
                    "snapshot_utc": snapshot_utc,
                    "slug": slug,
                    "city": loc.get("name", ""),
                    "state_code": loc.get("state_code", ""),
                    "country_code": loc.get("country", ""),
                    "elevation_m": elev,
                    "offset_hours": p.get("offset_hours", ""),
                    "time_local": p.get("time_local", ""),
                    "pressure_msl_hpa": p.get("pressure_msl_hpa", ""),
                    "delta_3h_hpa": p.get("delta_3h_hpa", ""),
                    "delta_6h_hpa": p.get("delta_6h_hpa", ""),
                    "risk_level": p.get("risk_level", ""),
                }
            )

        print(
            f"[OK] {idx:2d}/15 {city_query:20s} -> {slug:24s} elev={elev:4}m "
            f"drops={len(drops)} rebounds={len(rebounds)} timeline_pts={len(timeline)}"
        )
        time.sleep(0.25)

    summary_path = out_dir / f"barometric-pressure-sample-{args.date}.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary_rows)

    timeline_path = out_dir / f"barometric-pressure-timeline-{args.date}.csv"
    with timeline_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=TIMELINE_FIELDS)
        writer.writeheader()
        writer.writerows(timeline_rows)

    print(f"Wrote {len(summary_rows)} rows to {summary_path}")
    print(f"Wrote {len(timeline_rows)} rows to {timeline_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
