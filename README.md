# sf-muni-waybar

Real-time SF Muni arrival times in your Waybar or EWW status bar, powered by the [511.org Transit API](https://511.org/open-data/transit).

Tested on Hyprland and Sway (Raspberry Pi 5, Raspberry Pi OS).

```
🚌  19 3m · 12m   48 Now · 8m
```

Hovering the widget shows a tooltip with named routes and stop location.

---

## Prerequisites

- Python 3 (standard library only — no pip installs needed)
- A free 511.org API key: https://511.org/open-data/token

---

## Setup

### 1. Get a 511.org API key

Register at https://511.org/open-data/token. The key is emailed to you within a few minutes.

### 2. Save your API key

Store it in a plain text file (one line, no newline):

```bash
echo -n "your-key-here" > ~/.config/waybar/scripts/.511_api_key
chmod 600 ~/.config/waybar/scripts/.511_api_key
```

Alternatively, export it as an environment variable: `export MUNI_511_API_KEY=your-key-here`

### 3. Find your stop codes

Look up stop codes for your lines at:
https://511.org/open-data/transit → "Stop Monitoring" → browse by agency `SF`

Or use the API explorer to search by street intersection.

### 4. Edit the script

Open `waybar/muni.py` and update these two values near the top:

```python
STOP_FOR_LINE = {"19": "15227", "48": "13450"}
LINES = ["19", "48"]
```

Replace the line numbers and stop codes with your own. Each line maps to the stop code where you want to catch that bus.

### 5. Install the script

```bash
mkdir -p ~/.config/waybar/scripts
cp waybar/muni.py ~/.config/waybar/scripts/muni.py
chmod +x ~/.config/waybar/scripts/muni.py
```

### 6. Add to Waybar config

Add the module definition (see `waybar/module.jsonc`) to your bar config or a UserModules include file, then add `"custom/muni"` to your `modules-left/center/right` list.

---

## EWW

The `eww/` directory contains a version that outputs `{"line19": "Xm · Ym", "line48": "Xm · Ym"}` JSON for use with [EWW](https://github.com/elkowar/eww) widgets. EWW is a Wayland/X11 widget framework that lets you place fully custom widgets anywhere on the screen — more flexible than Waybar but requires writing your own layout in its Yuck DSL. The EWW script hits a single stop and filters by line, so set `STOP_ID` to whichever stop serves both of your lines.

---

## Customization

- **Arrival count**: change `times[:2]` to `times[:3]` to show 3 upcoming buses
- **Urgency threshold**: the `t <= 5` check in `label()` controls when arrivals go red
- **Poll interval**: the `"interval": 30` in `module.jsonc` controls how often Waybar re-runs the script (seconds)
- **Tooltip text**: edit the `tooltip` f-string in `muni.py` to reflect your stop location and route names
