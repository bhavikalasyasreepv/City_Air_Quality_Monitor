"""
CITY AIR QUALITY MONITOR
A Python-only hackathon project.

Features:
- Fetch hourly PM2.5 forecasts from Open-Meteo Air Quality API
- Classify readings as Good, Moderate, or Poor (project thresholds)
- Show the five highest forecast hours
- Save readings to CSV
- Plot one city or compare three Indian cities

Install:
    pip install -r requirements.txt

Run:
    python air_quality_monitor.py
"""

import csv
import os
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import requests

CITIES = {
    "Hyderabad": (17.3850, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
}

CSV_FILE = Path(__file__).with_name("air_quality_data.csv")
API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
TIMEOUT_SECONDS = 20


def classify_pm25(value):
    """Simple project labels based on PM2.5 concentration in µg/m³."""
    if value <= 15:
        return "Good"
    if value <= 35:
        return "Moderate"
    return "Poor"


def fetch_hourly_data(city):
    """Return a list of (ISO time, PM2.5) pairs for the selected city."""
    latitude, longitude = CITIES[city]
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "pm2_5",
        "timezone": "Asia/Kolkata",
        "forecast_days": 1,
    }

    try:
        response = requests.get(API_URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()

        hourly = payload.get("hourly", {})
        times = hourly.get("time", [])
        values = hourly.get("pm2_5", [])

        records = [
            (time_value, float(pm_value))
            for time_value, pm_value in zip(times, values)
            if pm_value is not None
        ]
        return records

    except requests.RequestException as exc:
        print(f"\nCould not connect to the air-quality service: {exc}")
    except (ValueError, TypeError, AttributeError) as exc:
        print(f"\nThe API returned data in an unexpected format: {exc}")

    return []


def save_to_csv(city, records):
    """Append records to CSV and write the header only for a new file."""
    if not records:
        return

    file_exists = CSV_FILE.exists() and CSV_FILE.stat().st_size > 0

    with CSV_FILE.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if not file_exists:
            writer.writerow(["saved_at", "city", "forecast_time", "pm2_5_ug_m3", "label"])

        saved_at = datetime.now().astimezone().isoformat(timespec="seconds")
        for forecast_time, value in records:
            writer.writerow([
                saved_at,
                city,
                forecast_time,
                f"{value:.2f}",
                classify_pm25(value),
            ])

    print(f"Data saved to: {CSV_FILE.name}")


def display_report(city, records):
    if not records:
        print("No readings are available.")
        return

    values = [value for _, value in records]
    average = sum(values) / len(values)

    print("\n" + "=" * 58)
    print(f"AIR QUALITY REPORT — {city}")
    print("=" * 58)
    print(f"{'Time':<22}{'PM2.5 (µg/m³)':>17}   {'Label':<10}")
    print("-" * 58)

    for forecast_time, value in records:
        display_time = forecast_time.replace("T", " ")
        print(f"{display_time:<22}{value:>17.2f}   {classify_pm25(value):<10}")

    print("-" * 58)
    print(f"Daily forecast average: {average:.2f} µg/m³")
    print(f"Average project label:   {classify_pm25(average)}")

    print("\nFIVE HIGHEST FORECAST HOURS")
    for forecast_time, value in sorted(records, key=lambda item: item[1], reverse=True)[:5]:
        print(f"  {forecast_time.replace('T', ' ')}  |  {value:.2f} µg/m³  |  {classify_pm25(value)}")


def plot_city(city, records):
    if not records:
        print("No data available to plot.")
        return

    times = [time_value[11:16] for time_value, _ in records]
    values = [value for _, value in records]

    plt.figure(figsize=(11, 5))
    plt.plot(times, values, marker="o", linewidth=2, label=city)
    plt.axhline(15, linestyle="--", label="Good / Moderate boundary")
    plt.axhline(35, linestyle="--", label="Moderate / Poor boundary")
    plt.title(f"Hourly PM2.5 Forecast — {city}")
    plt.xlabel("Time (India)")
    plt.ylabel("PM2.5 (µg/m³)")
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()


def compare_cities():
    """Fetch all three cities and draw their hourly PM2.5 on one chart."""
    plt.figure(figsize=(11, 5))
    plotted = 0

    for city in CITIES:
        records = fetch_hourly_data(city)
        if not records:
            print(f"Skipping {city}: no data received.")
            continue

        save_to_csv(city, records)
        times = [time_value[11:16] for time_value, _ in records]
        values = [value for _, value in records]
        plt.plot(times, values, marker="o", linewidth=2, label=city)
        plotted += 1

    if plotted == 0:
        plt.close()
        print("No city data was received. Please check your internet connection.")
        return

    plt.title("Hourly PM2.5 Comparison — Indian Cities")
    plt.xlabel("Time (India)")
    plt.ylabel("PM2.5 (µg/m³)")
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()


def choose_city():
    names = list(CITIES)
    print("\nChoose a city:")
    for number, name in enumerate(names, start=1):
        print(f"{number}. {name}")

    choice = input("Enter city number: ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(names):
        return names[int(choice) - 1]

    print("Invalid city selection.")
    return None


def main():
    while True:
        print("\n" + "=" * 48)
        print("       CITY AIR QUALITY MONITOR")
        print("=" * 48)
        print("1. Check a city's hourly air quality")
        print("2. Compare Hyderabad, Delhi and Mumbai")
        print("3. Exit")

        choice = input("Enter your choice (1-3): ").strip()

        if choice == "1":
            city = choose_city()
            if city:
                records = fetch_hourly_data(city)
                if records:
                    display_report(city, records)
                    save_to_csv(city, records)
                    plot_city(city, records)
                else:
                    print("No data received. Check your internet connection and try again.")

        elif choice == "2":
            compare_cities()

        elif choice == "3":
            print("Thank you for using City Air Quality Monitor!")
            break

        else:
            print("Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
