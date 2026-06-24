#!/usr/bin/env python3
# Outputs {"line19": "Xm · Ym", "line48": "Xm · Ym"} JSON for EWW widget consumption.
import json, os, urllib.request
from datetime import datetime, timezone

API_KEY = os.environ.get("MUNI_511_API_KEY", "")
if not API_KEY:
    for path in [
        os.path.expanduser("~/.config/eww/scripts/.511_api_key"),
        os.path.expanduser("~/.511_api_key"),
    ]:
        try:
            with open(path) as f:
                API_KEY = f.read().strip()
            break
        except FileNotFoundError:
            pass

# Both lines share a nearby stop; adjust if your lines are at different stops.
STOP_ID = "13450"
LINES = ["19", "48"]

url = (
    f"https://api.511.org/transit/StopMonitoring"
    f"?api_key={API_KEY}&agency=SF&stopCode={STOP_ID}&format=json"
)

try:
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = json.load(resp)

    visits = (
        data.get("ServiceDelivery", {})
        .get("StopMonitoringDelivery", {})
        .get("MonitoredStopVisit", [])
    )

    now = datetime.now(timezone.utc)
    result = {}

    for line in LINES:
        times = []
        for v in visits:
            journey = v.get("MonitoredVehicleJourney", {})
            line_ref = journey.get("LineRef", "")
            if line_ref == line or line_ref.endswith(line):
                call = journey.get("MonitoredCall", {})
                arrival = call.get("ExpectedArrivalTime") or call.get("AimedArrivalTime")
                if arrival:
                    try:
                        dt = datetime.fromisoformat(arrival)
                        mins = round((dt.timestamp() - now.timestamp()) / 60)
                        if mins >= 0:
                            times.append(mins)
                    except Exception:
                        pass
        times.sort()
        if times:
            parts = ["Now" if t == 0 else f"{t}m" for t in times[:2]]
            result[f"line{line}"] = "  ·  ".join(parts)
        else:
            result[f"line{line}"] = "--"

    print(json.dumps(result))

except Exception:
    print(json.dumps({"line19": "??", "line48": "??"}))
