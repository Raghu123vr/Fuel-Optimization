from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from routing.services.route_service import (
    get_coordinates_from_city,
    get_route
)
from routing.services.fuel_service import calculate_fuel_plan

@api_view(["GET","POST"])
def optimize_route(request):

    start_input = request.data.get("start")
    end_input = request.data.get("end")

    if not start_input or not end_input:
        return Response({"error": "Start and End required"}, status=400)

    start_coords = get_coordinates_from_city(start_input)
    end_coords = get_coordinates_from_city(end_input)

    if not start_coords or not end_coords:
        return Response({"error": "Invalid city name"}, status=400)

    route_result = get_route(start_coords, end_coords)

    if not route_result:
        return Response({"error": "Route not found"}, status=400)

    fuel_plan = calculate_fuel_plan(
        route_result["distance_meters"]
    )

    return Response({
        "distance_miles": round(route_result["distance_meters"] / 1609.34, 2),
        "duration_minutes": round(route_result["duration_seconds"] / 60, 2),
        "polyline": route_result["polyline"],
        "fuel_stops": fuel_plan["fuel_stops"],
        "total_fuel_cost": fuel_plan["total_fuel_cost"]
    })
