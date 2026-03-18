Cesium.Ion.defaultAccessToken = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiIyYjg5ZWI0Ny0zNjYwLTRjOTctYjljMy1hMDU0YmE1NzhlOWIiLCJpZCI6MzkzMDEzLCJpYXQiOjE3NzE3NjMzNjB9.Wd_LLLSkykouKM7rqr4bODHSzF_V7mfddEOyc9e0oGU";

const viewer = new Cesium.Viewer("cesiumContainer", {
  terrainProvider: new Cesium.EllipsoidTerrainProvider(),
  animation: false,
  timeline: false
});

const aircraftEntities = {};

// Hardcoded WebSocket URL
const ws = new WebSocket("ws://127.0.0.1:8000/ws");

ws.onopen = function () {
  console.log("WebSocket connected");
};

ws.onmessage = function (event) {
  const geojson = JSON.parse(event.data);

  geojson.features.forEach(feature => {
    const id = feature.properties.icao24;
    const lon = feature.geometry.coordinates[0];
    const lat = feature.geometry.coordinates[1];
    const altitude = feature.properties.altitude || 0;

    const position = Cesium.Cartesian3.fromDegrees(lon, lat, altitude);

    if (aircraftEntities[id]) {
      aircraftEntities[id].position = position;
    } else {
      aircraftEntities[id] = viewer.entities.add({
        id: id,
        position: position,
        point: {
          pixelSize: 6,
          color: Cesium.Color.LIME
        }
      });
    }
  });

  document.getElementById("count").innerText = geojson.features.length;
};

ws.onerror = function (error) {
  console.error("WebSocket error:", error);
};
