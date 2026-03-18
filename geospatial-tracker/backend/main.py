
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
import asyncio
import json
from opensky import fetch_aircraft

app = FastAPI()

# Serve frontend from backend (no CORS problems)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

clients = []


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)
    print("WebSocket connected")

    try:
        while True:
            await asyncio.sleep(1000)  # keep connection alive
    except WebSocketDisconnect:
        clients.remove(websocket)
        print("WebSocket disconnected")

async def broadcast_loop():
    while True:
        aircraft = await fetch_aircraft()

        geojson = {
            "type": "FeatureCollection",
            "features": []
        }

        for ac in aircraft:
            geojson["features"].append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [ac["longitude"], ac["latitude"]],
                },
                "properties": {
                    "icao24": ac["icao24"],
                    "callsign": ac["callsign"],
                    "altitude": ac["altitude"],
                    "velocity": ac["velocity"],
                    "heading": ac["heading"]
                }
            })

        message = json.dumps(geojson)

        for client in clients.copy():
            try:
                await client.send_text(message)
            except:
                clients.remove(client)

        await asyncio.sleep(10)


@app.on_event("startup")
async def startup():
    asyncio.create_task(broadcast_loop())



