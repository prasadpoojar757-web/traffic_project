let map;
let routeLayers = [];

async function predictTraffic() {

    const source = document.getElementById("source").value;
    const destination = document.getElementById("destination").value;

    if (!source || !destination) {
        alert("Enter both source and destination");
        return;
    }

    document.getElementById("results").innerHTML = "Calculating route...";

    const response = await fetch("/route", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ source, destination })
    });

    const data = await response.json();

    if (data.error) {
        document.getElementById("results").innerHTML = data.error;
        return;
    }

    document.getElementById("results").innerHTML = `
        <h3>Route Analysis (15–30 mins ahead)</h3>
        <b>Recommended Route: Route ${data.recommended.route_id}</b><br>
        Distance: ${data.recommended.distance} km<br>
        Time: ${data.recommended.duration} mins<br>
        Predicted Congestion:
        <span style="color:${data.recommended.color}">
        ${data.recommended.status} (${data.recommended.congestion})
        </span><br><br>
        <a href="${data.google_maps_url}" target="_blank">
        Open in Google Maps
        </a>
    `;

    if (!map) {
        map = L.map('map').setView([12.97, 77.59], 11);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);
    }

    routeLayers.forEach(layer => map.removeLayer(layer));
    routeLayers = [];

    data.routes.forEach(route => {

        const geoJson = {
            type: "Feature",
            geometry: route.geometry
        };

        const layer = L.geoJSON(geoJson, {
            style: {
                color: route.route_id === data.recommended.route_id ? "blue" : "gray",
                weight: route.route_id === data.recommended.route_id ? 6 : 3
            }
        }).addTo(map);

        routeLayers.push(layer);
        map.fitBounds(layer.getBounds());
    });
}