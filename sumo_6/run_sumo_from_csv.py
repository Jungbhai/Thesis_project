import os
import sys
import subprocess
import pandas as pd

# ========= SETTINGS =========

# Path to SUMO tools folder (adjust if different)
SUMO_TOOLS_DIR = r"C:\Program Files (x86)\Eclipse\Sumo\tools"

# Path to randomTrips.py
RANDOM_TRIPS = os.path.join(SUMO_TOOLS_DIR, "randomTrips.py")

# Name of SUMO configuration file
SUMO_CONFIG = "map.sumo.cfg"

# CSV and date
CSV_FILE = "transportation.csv"
# Date as it appears logically in your data: 4 March 2016
DATE_STR = "4/3/2016"   # dd/mm/yyyy


# ========= HELPER =========

def run_cmd(cmd_list):
    """Run command and print it so you can see what is happening."""
    print("\n>>> Running:", " ".join(cmd_list))
    subprocess.run(cmd_list, check=True)


# ========= MAIN =========

def main():
    print("Loading CSV:", CSV_FILE)
    df = pd.read_csv(CSV_FILE)

    # ✅ Parse the date column correctly: dd/mm/YYYY HH:MM
    # Example values: "14/03/2016 0:00"
    df["datetime"] = pd.to_datetime(
        df["5 Minutes"],
        format="%d/%m/%Y %H:%M"   # day/month/year hour:minute
    )

    # ✅ Target one specific day: 4/3/2016 (4 March 2016)
    target_day = pd.to_datetime(DATE_STR, dayfirst=True).date()

    df_day = df[df["datetime"].dt.date == target_day]

    print(f"Rows for {target_day}: {len(df_day)}")
    if df_day.empty:
        print("⚠️  No data found for that date in transportation.csv!")
    else:
        out_csv = f"transportation_{target_day}.csv"
        df_day.to_csv(out_csv, index=False)
        print(f"✅ Filtered data for {target_day} saved to {out_csv}")

    # ---- STEP 1: Build SUMO network from map.osm ----
    run_cmd([
        "netconvert",
        "--osm-files", "map.osm",
        "--lefthand",
        "--output.street-names",
        "-o", "map.net.xml"
    ])

    # ---- STEP 2: Generate polygons (buildings, parks, etc.) ----
    run_cmd([
        "polyconvert",
        "--net-file", "map.net.xml",
        "--osm-files", "map.osm",
        "--type-file", "typemap.xml",
        "-o", "map.poly.xml"
    ])

    # ---- STEP 3: Generate random trips (as per your original commands) ----
    # First call (no explicit route file given)
    run_cmd([
        sys.executable,
        RANDOM_TRIPS,
        "-n", "map.net.xml",
        "-e", "100",
        "-l"
    ])

    # Second call: generate routes into map.rou.xml
    run_cmd([
        sys.executable,
        RANDOM_TRIPS,
        "-n", "map.net.xml",
        "-r", "map.rou.xml",
        "-e", "100",
        "-l"
    ])

    # ---- STEP 4: Run SUMO GUI simulation ----
    run_cmd([
        "sumo-gui",
        SUMO_CONFIG
    ])

    print("\n✅ Simulation complete! SUMO-GUI should now be running.")


if __name__ == "__main__":
    main()
