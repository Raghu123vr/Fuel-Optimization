import requests
from django.conf import settings
import polyline


# -----------------------------
# 1️⃣ Convert City → Coordinates
# -----------------------------
def get_coordinates_from_city(city_name):
    url = "https://api.openrouteservice.org/geocode/search"

    headers = {
        "Authorization": settings.OPENROUTE_API_KEY
    }

    params = {
        "text": city_name,
        "size": 1
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        return None

    data = response.json()

    if not data.get("features"):
        return None

    coords = data["features"][0]["geometry"]["coordinates"]
    lon, lat = coords

    return f"{lat},{lon}"


# -----------------------------
# 2️⃣ Get Route + Distance + Polyline
# -----------------------------
def get_route(start_coords, end_coords):

    url = "https://api.openrouteservice.org/v2/directions/driving-car"

    headers = {
        "Authorization": settings.OPENROUTE_API_KEY,
        "Content-Type": "application/json"
    }

    # Convert string → float
    start_lat, start_lon = map(float, start_coords.split(","))
    end_lat, end_lon = map(float, end_coords.split(","))

    # IMPORTANT → longitude first
    start = [start_lon, start_lat]
    end = [end_lon, end_lat]

    body = {
        "coordinates": [start, end]
    }

    response = requests.post(url, json=body, headers=headers)

    if response.status_code != 200:
        print(response.text)
        return None

    data = response.json()

    route = data["routes"][0]

    distance = route["summary"]["distance"]
    duration = route["summary"]["duration"]

    encoded_polyline = route["geometry"]

    decoded_polyline = polyline.decode(encoded_polyline)

    return {
        "distance_meters": distance,
        "duration_seconds": duration,
        "polyline":   encoded_polyline
    }