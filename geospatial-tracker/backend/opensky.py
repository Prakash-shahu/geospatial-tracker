import httpx
import random
import time

OPENSKY_URL = "https://opensky-network.org/api/states/all"

_last_fetch_time = 0
_cached_data = []


def generate_fake_aircraft():
    aircraft = []
    for i in range(50):
        aircraft.append({
            "icao24": f"SIM{i}",
            "longitude": random.uniform(-180, 180),
            "latitude": random.uniform(-60, 80),
            "altitude": random.uniform(9000, 12000),
            "velocity": random.uniform(200, 300),
            "heading": random.uniform(0, 360),
            "callsign": f"SIM-{i}"
        })
    return aircraft


async def fetch_aircraft():
    global _last_fetch_time, _cached_data

    # Prevent rapid re-calls (30 sec cooldown)
    if time.time() - _last_fetch_time < 30:
        return _cached_data

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(OPENSKY_URL)

            if response.status_code != 200:
                print("Live API blocked. Switching to simulation.")
                aircraft = generate_fake_aircraft()
                _cached_data = aircraft
                _last_fetch_time = time.time()
                return aircraft

            data = response.json()

    except Exception:
        print("Live API failed. Switching to simulation.")
        aircraft = generate_fake_aircraft()
        _cached_data = aircraft
        _last_fetch_time = time.time()
        return aircraft

    aircraft_list = []

    for state in data.get("states", []):
        if state[5] and state[6]:
            aircraft_list.append({
                "icao24": state[0],
                "longitude": state[5],
                "latitude": state[6],
                "altitude": state[7] or 0,
                "velocity": state[9] or 0,
                "heading": state[10] or 0,
                "callsign": (state[1] or "").strip()
            })

    _cached_data = aircraft_list
    _last_fetch_time = time.time()

    return aircraft_list

