from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Initial drone data including GPS, battery, speed, and status
drones_data = {
    "Drone_01": {
        "lat": 19.0760,
        "lon": 72.8777,
        "altitude": 50,
        "speed": 15,
        "status": "Active",
        "mission": "Patrol",
        "battery": 85,
        "target_lat": 19.0760,
        "target_lon": 72.8777
    },
    "Drone_02": {
        "lat": 19.0330,
        "lon": 73.0297,
        "altitude": 45,
        "speed": 0,
        "status": "Idle",
        "mission": "None",
        "battery": 100,
        "target_lat": 19.0330,
        "target_lon": 73.0297
    }
}

# Predefined locations for deployment
locations = {
    "thane": {"lat": 19.2183, "lon": 72.9781},
    "navi mumbai": {"lat": 19.0657, "lon": 73.0090},
    "mumbai": {"lat": 19.0760, "lon": 72.8777},
    "sanpada": {"lat": 19.0650, "lon": 73.0100}
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/telemetry')
def telemetry():
    for drone_id, data in drones_data.items():
        if data["status"] == "Active":
            # Move towards target coordinates gradually
            lat_diff = data["target_lat"] - data["lat"]
            lon_diff = data["target_lon"] - data["lon"]
            
            if abs(lat_diff) > 0.0001 or abs(lon_diff) > 0.0001:
                data["lat"] += lat_diff * 0.1
                data["lon"] += lon_diff * 0.1
                data["speed"] = 25  # cruising speed during mission
                # Drain battery slowly during movement
                data["battery"] = max(5, data["battery"] - 0.5)
            else:
                data["speed"] = 0
                data["status"] = "Idle"
                data["mission"] = "Arrived / Standby"
                
    return jsonify(drones_data)

@app.route('/api/deploy', methods=['POST'])
def deploy():
    req = request.json
    drone_id = req.get('drone_id')
    destination = req.get('destination', '').lower().strip()
    
    if drone_id in drones_data and destination in locations:
        drones_data[drone_id]["target_lat"] = locations[destination]["lat"]
        drones_data[drone_id]["target_lon"] = locations[destination]["lon"]
        drones_data[drone_id]["status"] = "Active"
        drones_data[drone_id]["mission"] = f"Heading to {destination.title()}"
        return jsonify({"success": True})
        
    return jsonify({"success": False, "error": "Invalid drone or destination"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)        