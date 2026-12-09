# City Air Quality Monitor

A Python-only hackathon project that retrieves hourly PM2.5 forecasts for
Hyderabad, Delhi, and Mumbai using the Open-Meteo Air Quality API.

## Features
- Hourly PM2.5 forecast for a selected city
- Simple Good / Moderate / Poor project labels
- Five highest forecast hours
- Daily forecast readings appended to a CSV file
- Line chart for one city
- Three-city comparison chart

## Requirements
- Python 3.9 or newer
- Internet connection
- Packages listed in `requirements.txt`

## Setup
Open a terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
python air_quality_monitor.py
```

## Output
`air_quality_data.csv` is created automatically when readings are saved.

## Important note
The labels in this student project use simple PM2.5 thresholds:
- Good: up to 15 µg/m³
- Moderate: above 15 and up to 35 µg/m³
- Poor: above 35 µg/m³

These are simplified project labels, not official AQI categories or health
advice. Open-Meteo supplies forecast data, so values may differ from
measurements at local monitoring stations.
