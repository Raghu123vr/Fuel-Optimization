import os
import pandas as pd
from django.conf import settings


MAX_RANGE_MILES = 500
MPG = 10


# -----------------------------
# Load Fuel CSV Safely
# -----------------------------
def load_fuel_data():
    file_path = os.path.join(
        settings.BASE_DIR,
        "routing",
        "data",
        "fuel-prices-for-be-assessment.csv"
    )

    df = pd.read_csv(file_path)

    # Clean column names (remove spaces)
    df.columns = df.columns.str.strip()

    return df


# -----------------------------
# Fuel Optimization Logic
# -----------------------------
def calculate_fuel_plan(distance_meters):

    fuel_data = load_fuel_data()

    # Convert distance
    distance_miles = distance_meters / 1609.34

    # Total fuel required
    total_gallons_needed = distance_miles / MPG

    # Number of full tank stops
    stops_needed = int(distance_miles // MAX_RANGE_MILES)

    # Sort stations by cheapest price
    fuel_data = fuel_data.sort_values("Retail Price")

    fuel_stops = []
    total_cost = 0

    gallons_per_full_tank = MAX_RANGE_MILES / MPG  # 50 gallons

    # -----------------------------
    # Add Full Tank Stops
    # -----------------------------
    for i in range(stops_needed):

        station = fuel_data.iloc[i % len(fuel_data)]

        price = station["Retail Price"]
        cost = gallons_per_full_tank * price

        total_cost += cost

        fuel_stops.append({
            "truckstop_name": station["Truckstop Name"],
            "city": station["City"],
            "state": station["State"],
            "price_per_gallon": round(price, 3),
            "gallons_filled": gallons_per_full_tank,
            "cost": round(cost, 2)
        })

    # -----------------------------
    # Remaining Distance Fuel
    # -----------------------------
    remaining_miles = distance_miles % MAX_RANGE_MILES

    if remaining_miles > 0:
        gallons = remaining_miles / MPG
        cheapest_price = fuel_data.iloc[0]["Retail Price"]

        remaining_cost = gallons * cheapest_price
        total_cost += remaining_cost

    return {
        "fuel_stops": fuel_stops,
        "total_fuel_cost": round(total_cost, 2),
        "total_gallons_used": round(total_gallons_needed, 2)
    }