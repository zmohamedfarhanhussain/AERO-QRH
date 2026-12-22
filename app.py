import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from config import Config
from mistral_engine import MistralQRHEngine
from qrh_database import get_all_scenarios, get_procedure_by_code, QRH_PROCEDURES

app = Flask(__name__)
CORS(app)
app.config.from_object(Config)

# Initialize Mistral QRH Diagnostic Engine
qrh_engine = MistralQRHEngine()


@app.route("/")
def index():
    """Main Electronic Flight Bag (EFB) Cockpit Interface."""
    scenarios = get_all_scenarios()
    return render_template("index.html", scenarios=scenarios)


@app.route("/api/diagnose", methods=["POST"])
def diagnose():
    """
    Receives pilot voice transcript or text symptoms.
    Uses Mistral AI to evaluate and return prioritized emergency checklist.
    """
    data = request.get_json() or {}
    symptoms = data.get("symptoms", "").strip()
    aircraft = data.get("aircraft", "Boeing 737 / Airbus A320")

    if not symptoms:
        return jsonify({"error": "No emergency symptoms provided."}), 400

    try:
        diagnosis = qrh_engine.diagnose_emergency(symptoms, aircraft_model=aircraft)
        return jsonify({
            "status": "success",
            "data": diagnosis
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/scenarios", methods=["GET"])
def list_scenarios():
    """Returns pre-configured real-world emergency scenarios."""
    return jsonify({
        "status": "success",
        "scenarios": get_all_scenarios()
    })


@app.route("/api/scenario/<code>", methods=["GET"])
def get_scenario(code):
    """Retrieve full official QRH procedure for an emergency scenario."""
    proc = get_procedure_by_code(code)
    if not proc:
        return jsonify({"status": "error", "message": "Procedure not found"}), 404
    
    formatted = qrh_engine._format_local_qrh_as_response(proc, "Official Aircraft FCOM/QRH Standard")
    return jsonify({
        "status": "success",
        "data": formatted
    })


@app.route("/api/telemetry/<emergency_code>", methods=["GET"])
def get_telemetry_preset(emergency_code):
    """
    Returns realistic Primary Flight Display (PFD) telemetry values
    for cockpit HUD animation based on emergency state.
    """
    telemetry_presets = {
        "RUNAWAY_STABILIZER": {
            "pitch": -8.5,
            "roll": 3.0,
            "altitude": 5400,
            "airspeed": 320,
            "vspeed": -4500,
            "n1": 92.0,
            "flaps": 0,
            "gear": "UP",
            "ap_status": "DISCONNECTED",
            "at_status": "DISCONNECTED",
            "trim_status": "RUNAWAY NOSE DOWN"
        },
        "CABIN_ALTITUDE_DECOMPRESSION": {
            "pitch": -12.0,
            "roll": 0.0,
            "altitude": 28400,
            "airspeed": 330,
            "vspeed": -6200,
            "n1": 28.0,
            "flaps": 0,
            "gear": "UP",
            "cabin_alt": 14500,
            "oxygen_deployed": True,
            "ap_status": "DISCONNECTED",
            "at_status": "ARMED"
        },
        "AIRSPEED_UNRELIABLE": {
            "pitch": 5.0,
            "roll": 0.5,
            "altitude": 35000,
            "airspeed": 120,  # Erroneous probe reading
            "true_airspeed": 440,
            "vspeed": 0,
            "n1": 85.0,
            "flaps": 0,
            "gear": "UP",
            "pitot_heat": "FAIL",
            "stall_warning": "INTERMITTENT"
        },
        "ENGINE_FIRE_SEVERE_DAMAGE": {
            "pitch": 7.5,
            "roll": -4.0,  # Asymmetric yaw/roll
            "altitude": 1800,
            "airspeed": 175,
            "vspeed": 650,
            "eng1_n1": 0.0,
            "eng2_n1": 98.5,
            "eng1_egt": 980,  # High fire temp
            "eng2_egt": 640,
            "rudder_trim": "RIGHT 6°"
        },
        "DUAL_ENGINE_FAILURE": {
            "pitch": -5.0,
            "roll": 0.0,
            "altitude": 3200,
            "airspeed": 210,
            "vspeed": -1400,
            "eng1_n1": 12.0,  # Windmilling
            "eng2_n1": 11.5,
            "rat_deployed": True,
            "apu_running": True
        },
        "WINDSHEAR_ESCAPE": {
            "pitch": 15.0,
            "roll": 2.0,
            "altitude": 350,
            "airspeed": 128,  # Decaying near stall
            "vspeed": -800,
            "n1": 102.0,  # Max TOGA
            "flaps": 30,
            "gear": "DOWN"
        }
    }

    code = emergency_code.upper()
    
    # 1. Exact match
    if code in telemetry_presets:
        return jsonify({"status": "success", "telemetry": telemetry_presets[code]})
        
    # 2. Intelligent semantic keyword match
    if any(k in code for k in ["DUAL", "ALL_ENGINE", "GLIDE", "FLAMEOUT", "BOTH", "ENGINE_DUAL"]):
        return jsonify({"status": "success", "telemetry": telemetry_presets["DUAL_ENGINE_FAILURE"]})
    if any(k in code for k in ["STAB", "TRIM", "RUNAWAY", "MCAS", "NOSE_DOWN"]):
        return jsonify({"status": "success", "telemetry": telemetry_presets["RUNAWAY_STABILIZER"]})
    if any(k in code for k in ["DECOMP", "CABIN", "PRESSURE", "OXYGEN", "DOOR_PLUG"]):
        return jsonify({"status": "success", "telemetry": telemetry_presets["CABIN_ALTITUDE_DECOMPRESSION"]})
    if any(k in code for k in ["AIRSPEED", "PITOT", "STATIC", "PROBE", "DISAGREE", "UNRELIABLE"]):
        return jsonify({"status": "success", "telemetry": telemetry_presets["AIRSPEED_UNRELIABLE"]})
    if any(k in code for k in ["FIRE", "DAMAGE", "SEPARATION", "FLAMES"]):
        return jsonify({"status": "success", "telemetry": telemetry_presets["ENGINE_FIRE_SEVERE_DAMAGE"]})
    if any(k in code for k in ["WINDSHEAR", "MICROBURST", "SHEAR", "DOWNDRAFT"]):
        return jsonify({"status": "success", "telemetry": telemetry_presets["WINDSHEAR_ESCAPE"]})
    if "ENGINE" in code:
        return jsonify({"status": "success", "telemetry": telemetry_presets["ENGINE_FIRE_SEVERE_DAMAGE"]})

    preset = telemetry_presets.get("RUNAWAY_STABILIZER")
    return jsonify({"status": "success", "telemetry": preset})


@app.route("/api/airports/all", methods=["GET"])
def get_all_airports():
    """Returns the curated airport database for tactical map rendering."""
    from diversion_engine import AIRPORTS_DB
    return jsonify({"status": "success", "airports": AIRPORTS_DB})


@app.route("/api/diversion/evaluate", methods=["POST"])
def evaluate_diversion():
    """
    Evaluates candidate diversion airports given aircraft position, altitude,
    aircraft type, and emergency condition.
    Returns ranked airports, glide range, and Mistral AI tactical briefing.
    """
    from diversion_engine import (
        evaluate_candidate_airports,
        calculate_glide_footprint_nm,
        generate_mistral_diversion_briefing
    )

    data = request.get_json() or {}
    cur_lat = float(data.get("lat", 40.7128))
    cur_lon = float(data.get("lon", -74.0060))
    cur_alt = float(data.get("altitude_ft", 12000))
    aircraft = data.get("aircraft", "Boeing 737 MAX 8/9")
    emergency = data.get("emergency_type", "GENERAL")

    glide_range_nm = calculate_glide_footprint_nm(cur_alt, aircraft)
    candidates = evaluate_candidate_airports(cur_lat, cur_lon, cur_alt, aircraft, emergency)
    briefing = generate_mistral_diversion_briefing(candidates, aircraft, cur_alt, emergency)

    return jsonify({
        "status": "success",
        "aircraft_pos": {"lat": cur_lat, "lon": cur_lon, "alt_ft": cur_alt},
        "glide_range_nm": glide_range_nm,
        "candidates": candidates,
        "briefing": briefing
    })


@app.route("/api/metar/<icao>", methods=["GET"])
def get_metar(icao):
    """Retrieve live METAR weather for an airport."""
    from diversion_engine import fetch_live_metar
    metar = fetch_live_metar(icao.upper())
    return jsonify({"status": "success", "icao": icao.upper(), "data": metar})



if __name__ == "__main__":
    port = Config.PORT
    print(f"\n=======================================================")
    print(f"  AI EMERGENCY QRH CO-PILOT SYSTEM INITIALIZED")
    print(f"  Cockpit EFB Server running on: http://127.0.0.1:{port}")
    print(f"  AI Core: Mistral AI ({Config.MISTRAL_MODEL})")
    print(f"=======================================================\n")
    app.run(host="0.0.0.0", port=port, debug=Config.DEBUG)
