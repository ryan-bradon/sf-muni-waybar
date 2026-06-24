#!/usr/bin/env python3
import json, os, urllib.request
from datetime import datetime, timezone

API_KEY = os.environ.get("MUNI_511_API_KEY", "")
if not API_KEY:
    for path in [
        os.path.expanduser("~/.config/hypr/UserScripts/.511_api_key"),
        os.path.expanduser("~/.config/waybar/.511_api_key"),
        os.path.expanduser("~/.511_api_key"),
    ]:
        try:
            with open(path) as f:
                API_KEY = f.read().strip()
            break
        except FileNotFoundError:
            pass

# Map line number -> stop code for the 511.org StopMonitoring API.
# Look up stop codes at https://511.org/open-data/transit
STOP_FOR_LINE = {"19": "15227", "48": "13450"}
LINES = ["19", "48"]


def fetch_visits(stop_id):
    url = (
        f"https://api.511.org/transit/StopMonitoring"
        f"?api_key={API_KEY}&agency=SF&stopCode={stop_id}&format=json"
    )
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = json.load(resp)
    return (
        data.get("ServiceDelivery", {})
        .get("StopMonitoringDelivery", {})
        .get("MonitoredStopVisit", [])
    )


try:
    now = datetime.now(timezone.utc)
    arrivals = {}

    for line in LINES:
        visits = fetch_visits(STOP_FOR_LINE[line])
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

        def label(t):
            s = "Now" if t == 0 else f"{t}m"
            return f'<span foreground="red"><b>{s}</b></span>' if t <= 5 else s

        arrivals[line] = [label(t) for t in times[:2]]

    def fmt(line):
        parts = arrivals.get(line, [])
        return " · ".join(parts) if parts else "--"

    text = f"🚌  19 {fmt('19')}   48 {fmt('48')}"
    tooltip = (
        f"🎆✨ Muni Real-Time Updates! ✨🎆\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📍 Kansas &amp; 22nd\n\n"
        f"🚌 19-Polk:      {fmt('19')}\n"
        f"🚌 48-Quintara:  {fmt('48')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕐 Live arrivals · SF Muni 🌉"
    )

    print(json.dumps({"text": text, "tooltip": tooltip, "class": "muni"}))

except Exception:
    print(json.dumps({"text": "🚌  --", "tooltip": "Muni: unavailable", "class": "muni error"}))
