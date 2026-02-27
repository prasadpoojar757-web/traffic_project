print("SMART TRAFFIC DIGITAL TWIN - REAL ROUTING MODE")

from flask import Flask, request, jsonify, render_template
import requests
import random

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/route", methods=["POST"])
def get_route():

    data = request.json
    source = data.get("source")
    destination = data.get("destination")

    if not source or not destination:
        return jsonify({"error": "Enter source and destination"})

    try:
        headers = {"User-Agent": "traffic-digital-twin-app"}

        # 🔹 Geocode Source (India restricted)
        geo_source = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": source,
                "format": "json",
                "countrycodes": "in",
                "limit": 1
            },
            headers=headers
        ).json()

        if not geo_source:
            return jsonify({"error": "Source not found"})

        # 🔹 Geocode Destination
        geo_dest = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": destination,
                "format": "json",
                "countrycodes": "in",
                "limit": 1
            },
            headers=headers
        ).json()

        if not geo_dest:
            return jsonify({"error": "Destination not found"})

        start = geo_source[0]
        end = geo_dest[0]

        # 🔹 Get real alternative routes
        route_response = requests.get(
            "https://router.project-osrm.org/route/v1/driving/"
            f"{start['lon']},{start['lat']};{end['lon']},{end['lat']}",
            params={
                "alternatives": "true",
                "overview": "full",
                "geometries": "geojson"
            },
            headers=headers
        ).json()

        if not route_response.get("routes"):
            return jsonify({"error": "Route not found"})

        routes = route_response["routes"]
        route_results = []

        for index, route_data in enumerate(routes):

            distance_km = round(route_data["distance"] / 1000, 2)
            duration_min = round(route_data["duration"] / 60)

            # 🔥 AI Congestion Prediction Layer
            weather_factor = random.choice([0, 10, 15])
            event_factor = random.choice([0, 20])

            base_score = min(int(distance_km * 2 + duration_min * 0.5), 100)
            congestion_score = min(base_score + weather_factor + event_factor, 100)

            if congestion_score < 30:
                status = "Low"
                color = "green"
            elif congestion_score < 60:
                status = "Medium"
                color = "orange"
            else:
                status = "High"
                color = "red"

            route_results.append({
                "route_id": index + 1,
                "distance": distance_km,
                "duration": duration_min,
                "congestion": congestion_score,
                "status": status,
                "color": color,
                "geometry": route_data["geometry"]
            })

        # 🔹 Recommend best route (lowest congestion)
        recommended = min(route_results, key=lambda x: x["congestion"])

        google_maps_url = f"https://www.google.com/maps/dir/{source}/{destination}"

        return jsonify({
            "routes": route_results,
            "recommended": recommended,
            "google_maps_url": google_maps_url
        })

    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)