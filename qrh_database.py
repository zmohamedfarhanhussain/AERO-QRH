"""
Aviation Quick Reference Handbook (QRH) Emergency Procedures Knowledge Base.
Contains standard ICAO, Boeing 737/777 and Airbus A320/A330 emergency procedures,
memory recall items, reference items, target flight physics parameters, and
historical aviation accident links.
"""

QRH_PROCEDURES = {
    "RUNAWAY_STABILIZER": {
        "title": "RUNAWAY STABILIZER / UNCOMMANDED TRIM",
        "aircraft_type": "Boeing 737 / 737 MAX",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Uncommanded continuous or repetitive stabilizer trim movement, pitch trim wheel spinning rapidly, control column force required to maintain attitude.",
        "memory_items": [
            {
                "id": 1,
                "action": "Control Column",
                "instruction": "HOLD FIRMLY to counteract pitch forces."
            },
            {
                "id": 2,
                "action": "Autopilot (if engaged)",
                "instruction": "DISENGAGE using AP disconnect switch on control wheel."
            },
            {
                "id": 3,
                "action": "Autothrottle (if engaged)",
                "instruction": "DISENGAGE using AT disconnect switch on thrust levers."
            },
            {
                "id": 4,
                "action": "Control Column and Thrust",
                "instruction": "OVERRIDE and control airplane pitch attitude and airspeed."
            },
            {
                "id": 5,
                "action": "STAB TRIM CUTOUT Switches (Both)",
                "instruction": "SET TO CUTOUT. If runaway stops, do NOT re-engage."
            },
            {
                "id": 6,
                "action": "Stabilizer Trim Wheel",
                "instruction": "GRASP AND MANUALLY TRIM to relieve residual column forces."
            }
        ],
        "reference_items": [
            "Maintain airspeed below 250 kts to prevent aerodynamic load lockout of manual trim wheel.",
            "Do NOT arm or engage Autopilot or Autothrottle for remainder of flight.",
            "Plan a straight-in approach at nearest suitable airport; use Flaps 15 landing procedure.",
            "Calculate revised VREF landing speed and landing distance (multiply by 1.3)."
        ],
        "target_physics": {
            "pitch_target": "+3° to +5° attitude",
            "thrust_target": "55% - 65% N1 for level flight",
            "speed_target": "210 - 230 kts (Avoid high dynamic pressure)"
        },
        "accident_context": {
            "flight": "Lion Air Flight 610 (2018) & Ethiopian Airlines Flight 302 (2019)",
            "aircraft": "Boeing 737 MAX 8",
            "failure_mode": "Single faulty Angle of Attack (AOA) sensor repeatedly triggered the Maneuvering Characteristics Augmentation System (MCAS), causing uncommanded stabilizer pitch-down trim.",
            "how_qrh_helps": "Immediately cutting out the STAB TRIM CUTOUT switches stops MCAS electrical motor drive permanently, allowing manual trim wheel recovery before aerodynamic forces lock the manual wheel."
        },
        "mayday_phraseology": "MAYDAY, MAYDAY, MAYDAY. [Callsign], UNCOMMANDED STABILIZER RUNAWAY, STABILIZER CUTOUT ENGAGED, REQUEST IMMEDIATE RADAR VECTORS AND BLOCK ALTITUDE."
    },

    "CABIN_ALTITUDE_DECOMPRESSION": {
        "title": "CABIN ALTITUDE WARNING / RAPID DECOMPRESSION",
        "aircraft_type": "Universal Transport Category (FAR 25 / CS 25)",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Cabin altitude exceeds 10,000 ft (warning horn sounding), master warning, sudden fog/mist in cabin, loud bang or rushing air sound, cabin rate of climb needle pegged up.",
        "memory_items": [
            {
                "id": 1,
                "action": "Oxygen Masks & Regulators",
                "instruction": "DON MASKS IMMEDIATELY (100% OXYGEN WITH EMERGENCY POSITIVE PRESSURE)."
            },
            {
                "id": 2,
                "action": "Crew Communications",
                "instruction": "ESTABLISH interphone communication ('Oxygen on, radio checked')."
            },
            {
                "id": 3,
                "action": "Passenger Oxygen Switch",
                "instruction": "PUSH / ON (Deploy cabin passenger drop-down masks)."
            },
            {
                "id": 4,
                "action": "Emergency Descent",
                "instruction": "INITIATE IMMEDIATE HIGH-SPEED EMERGENCY DESCENT TO 10,000 FT OR MEA."
            },
            {
                "id": 5,
                "action": "Thrust Levers",
                "instruction": "CLOSE / IDLE."
            },
            {
                "id": 6,
                "action": "Speedbrake Lever",
                "instruction": "EXTEND TO FLIGHT DETENT."
            }
        ],
        "reference_items": [
            "Set target altitude to 10,000 ft or Minimum Enroute Altitude (MEA) in mountainous terrain.",
            "If structural integrity is doubtful, limit airspeed to current speed or turbulence penetration speed; otherwise accelerate to VMO/MMO.",
            "Turn transponder to 7700 (Emergency).",
            "Advise ATC of emergency descent: 'MAYDAY, emergency descent passing FL...'."
        ],
        "target_physics": {
            "pitch_target": "-8° to -12° nose down in emergency descent",
            "thrust_target": "Flight Idle (IDLE N1)",
            "speed_target": "VMO / MMO (330 kts / M0.82) if no structural damage, or 250 kts if damaged"
        },
        "accident_context": {
            "flight": "Helios Airways Flight 522 (2005) & Alaska Airlines Flight 1282 (2024)",
            "aircraft": "Boeing 737-300 / Boeing 737-9 MAX",
            "failure_mode": "Helios: Cabin pressurization mode switch left in manual; crew suffered insidious hypoxia and became incapacitated. Alaska: Door plug blowout at 16,000 ft caused explosive decompression.",
            "how_qrh_helps": "Rule #1 is ALWAYS don crew oxygen mask within 5 seconds. Time of Useful Consciousness (TUC) at FL350 is only 30-60 seconds. Rapid descent to breathable air (10,000 ft) saves all occupants."
        },
        "mayday_phraseology": "MAYDAY, MAYDAY, MAYDAY. [Callsign], RAPID CABIN DECOMPRESSION, PERFORMING EMERGENCY DESCENT TO 10,000 FEET, SQUAWKING 7700."
    },

    "AIRSPEED_UNRELIABLE": {
        "title": "AIRSPEED UNRELIABLE / PITOT-STATIC ICING",
        "aircraft_type": "Airbus A320/A330 & Boeing 737/777",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Disagreement between Captain, First Officer, and Standby airspeed indicators, contradictory stall warnings, Pitot Heat failure, fluctuating indicated Mach.",
        "memory_items": [
            {
                "id": 1,
                "action": "Autopilot & Autothrottle",
                "instruction": "DISCONNECT BOTH IMMEDIATELY."
            },
            {
                "id": 2,
                "action": "Flight Directors (Both)",
                "instruction": "TURN OFF (Prevents following misleading guidance)."
            },
            {
                "id": 3,
                "action": "Pitch & Power (Memory Target - Above Thrust Reduction Alt)",
                "instruction": "SET PITCH +5° NOSE UP AND CLIMB THRUST (85% N1) for clean configuration."
            },
            {
                "id": 4,
                "action": "Pitch & Power (If Below Flap Retraction / Low Alt)",
                "instruction": "SET PITCH +10° NOSE UP AND 80% N1 (Flaps extended)."
            },
            {
                "id": 5,
                "action": "Flaps and Gear",
                "instruction": "MAINTAIN CURRENT CONFIGURATION. Do not change flaps or gear."
            }
        ],
        "reference_items": [
            "Cross-check GPS Groundspeed and Pitch/Power tables in QRH Section 10.",
            "Pitot heat switches: Verify ON.",
            "Identify and isolate the faulty Air Data Computer (ADC) / ADIRU using probe comparison.",
            "Level off at safe altitude; do not attempt approach until stable pitch/power attitude is cross-verified."
        ],
        "target_physics": {
            "pitch_target": "+5.0° (Cruise/Climb clean) or +10.0° (Takeoff/Approach)",
            "thrust_target": "85% N1 (Cruise/Climb) or 80% N1 (Approach)",
            "speed_target": "IGNORE INDICATED AIRSPEED; Fly Pitch + Power"
        },
        "accident_context": {
            "flight": "Air France Flight 447 (2009) & Birgenair Flight 301 (1996)",
            "aircraft": "Airbus A330-203 / Boeing 757-200",
            "failure_mode": "AF447: Pitot tubes blocked by supercooled ice crystals in an oceanic storm. Autopilot disconnected. The pilot made continuous nose-up inputs, stalling the aircraft from 38,000 ft while failing to recognize the stall because erratic airspeed caused intermittent stall alarms.",
            "how_qrh_helps": "Forces pilots to adhere to basic aerodynamics: 'Pitch + Power = Performance'. Ignoring indicated airspeed and holding +5° pitch and 85% thrust maintains level/climbing flight indefinitely."
        },
        "mayday_phraseology": "PAN-PAN, PAN-PAN, PAN-PAN. [Callsign], UNRELIABLE AIRSPEED INDICATIONS, FLYING PITCH AND POWER, REQUEST BLOCK ALTITUDE AND VECTORS TO CLEAR AIR."
    },

    "ENGINE_FIRE_SEVERE_DAMAGE": {
        "title": "ENGINE FIRE / SEVERE DAMAGE / SEPARATION",
        "aircraft_type": "Universal Multi-Engine Jet",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Continuous fire bell, master WARNING lights, ENG FIRE switch illuminated red, high EGT, abnormal N1/N2 vibration, airframe buffeting.",
        "memory_items": [
            {
                "id": 1,
                "action": "Affected Thrust Lever",
                "instruction": "CONFIRM WITH CO-PILOT AND CLOSE TO IDLE."
            },
            {
                "id": 2,
                "action": "Engine Start Lever / Fuel Control Switch",
                "instruction": "CONFIRM AND CUTOFF (Stops fuel flow to core)."
            },
            {
                "id": 3,
                "action": "Engine Fire Warning Switch",
                "instruction": "PULL (Isolates engine hydraulic, bleed air, and fuel shutoff valves)."
            },
            {
                "id": 4,
                "action": "Fire Extinguisher Bottle 1",
                "instruction": "ROTATE AND HOLD FOR 1 SECOND. Start 30-second stopwatch."
            },
            {
                "id": 5,
                "action": "If Fire Warning Persists after 30 sec",
                "instruction": "ROTATE TO SECOND BOTTLE AND DISCHARGE."
            }
        ],
        "reference_items": [
            "Trim rudder to counteract asymmetric thrust from dead engine.",
            "Set continuous maximum thrust on operative engine.",
            "Open APU bleed if necessary for electrical and pneumatic backup.",
            "Notify ATC: Declare MAYDAY, declare single-engine operations, and request priority landing."
        ],
        "target_physics": {
            "pitch_target": "+7° to +9° single engine climb attitude",
            "thrust_target": "Operating engine: Max Continuous Thrust (MCT)",
            "speed_target": "V2 / VREF + 20 single-engine safe speed"
        },
        "accident_context": {
            "flight": "British Airways Flight 2276 (Las Vegas, 2015) & Southwest Flight 1380 (2018)",
            "aircraft": "Boeing 777-200ER / Boeing 737-700",
            "failure_mode": "Uncontained engine turbine failure followed by engine nacelle fire during takeoff roll or cruise.",
            "how_qrh_helps": "Standardized two-pilot cross-confirmation ('Confirm Engine 1') prevents the fatal mistake of shutting down the good engine (e.g., British Midland Flight 92 at Kegworth)."
        },
        "mayday_phraseology": "MAYDAY, MAYDAY, MAYDAY. [Callsign], ENGINE NUMBER [1/2] FIRE, ENGINE SHUT DOWN AND EXTINGUISHER DISCHARGED, REQUEST IMMEDIATE RADAR VECTORS FOR RETURN."
    },

    "DUAL_ENGINE_FAILURE": {
        "title": "ALL ENGINE FAILURE / FLAMEOUT / FORCED LANDING",
        "aircraft_type": "Universal Multi-Engine Jet",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Total loss of thrust on all engines, generators drop off line, loss of main AC power, RAT (Ram Air Turbine) deploys or standby battery powers essential instruments.",
        "memory_items": [
            {
                "id": 1,
                "action": "Pitch Attitude",
                "instruction": "IMMEDIATELY ADJUST PITCH TO GLIDE SPEED (270 kts clean / approx -2.5°)."
            },
            {
                "id": 2,
                "action": "Engine Start Switches",
                "instruction": "FLT (FLIGHT) / CONT (Continuous ignition)."
            },
            {
                "id": 3,
                "action": "Engine Start Levers / Fuel Switches",
                "instruction": "CYCLE CUTOFF, THEN IDLE (Initiates in-flight windmill relight)."
            },
            {
                "id": 4,
                "action": "APU (Auxiliary Power Unit)",
                "instruction": "START (Provides essential AC power and bleed air for restart)."
            }
        ],
        "reference_items": [
            "Glide ratio: Approximately 2.5 nautical miles per 1,000 feet of altitude lost.",
            "Assess forced landing or ditching site immediately if below 5,000 ft.",
            "Do NOT extend flaps or gear until landing site is assured.",
            "Squawk 7700 and announce ditching/landing heading to ATC."
        ],
        "target_physics": {
            "pitch_target": "-2.5° glide attitude",
            "thrust_target": "Windmill relight airspeed: 270 - 300 kts",
            "speed_target": "Best Glide Speed (approx 210 kts clean at low altitude)"
        },
        "accident_context": {
            "flight": "US Airways Flight 1549 (Miracle on the Hudson, 2009) & British Airways Flight 009 (1982)",
            "aircraft": "Airbus A320 / Boeing 747-200",
            "failure_mode": "Dual engine ingestion of Canada geese (A320) or volcanic ash cloud over Mount Galunggung (BA009) resulting in all engines flaming out.",
            "how_qrh_helps": "Captain Sullenberger immediately turned on the APU (a step buried at the bottom of the long QRH checklist), preserving fly-by-wire flight envelope protection and allowing ditching control into the river."
        },
        "mayday_phraseology": "MAYDAY, MAYDAY, MAYDAY. [Callsign], DUAL ENGINE FLAMEOUT, GLIDING TOWARDS [Location/River], PREPARING FOR IMMEDIATE FORCED LANDING."
    },

    "SMOKE_FIRE_OR_FUMES": {
        "title": "SMOKE, FIRE OR FUMES IN FLIGHT",
        "aircraft_type": "Universal Transport Category",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Visible smoke, pungent electrical or chemical odor in cockpit or cabin, avionics smoke warning, cargo compartment fire warning.",
        "memory_items": [
            {
                "id": 1,
                "action": "Oxygen Masks & Goggles",
                "instruction": "DON MASKS AND SMOKE GOGGLES (100% EMERGENCY OXYGEN)."
            },
            {
                "id": 2,
                "action": "Crew Communications",
                "instruction": "ESTABLISH interphone communication."
            },
            {
                "id": 3,
                "action": "Recirculation Fan Switches",
                "instruction": "OFF (Prevents smoke circulation through air conditioning ducts)."
            },
            {
                "id": 4,
                "action": "Diversion",
                "instruction": "INITIATE IMMEDIATE DIVERSION TO NEAREST AIRPORT WITHOUT DELAY."
            }
        ],
        "reference_items": [
            "Aviation Golden Rule: You have an average of 15-18 minutes before an uncontrollable in-flight fire breaches flight controls.",
            "Do NOT spend time troubleshooting obscure electrical buses; LAND AS SOON AS POSSIBLE.",
            "Dump fuel if necessary, but do NOT delay approach for overweight landing.",
            "Open cockpit smoke clearing valve if smoke impairs instrument visibility."
        ],
        "target_physics": {
            "pitch_target": "Normal descent attitude",
            "thrust_target": "Flight idle for maximum descent rate",
            "speed_target": "VMO / MMO down to safe pattern altitude"
        },
        "accident_context": {
            "flight": "Swissair Flight 111 (1998) & UPS Flight 6 (Dubai, 2010)",
            "aircraft": "McDonnell Douglas MD-11 / Boeing 747-400F",
            "failure_mode": "In-flight electrical arcing in inflight entertainment wiring (Swissair) and lithium battery cargo fire (UPS 6). Crews delayed descent to dump fuel or troubleshoot, resulting in loss of flight control.",
            "how_qrh_helps": "Modern QRHs now stress: 'LAND AT NEAREST SUITABLE AIRPORT IMMEDIATELY'. Never troubleshoot for more than 3 minutes when smoke is persistent."
        },
        "mayday_phraseology": "MAYDAY, MAYDAY, MAYDAY. [Callsign], UNCONTROLLED SMOKE IN COCKPIT, REQUEST IMMEDIATE VECTORS FOR RUNWAY [Runway], LANDING OVERWEIGHT."
    },

    "WINDSHEAR_ESCAPE": {
        "title": "WINDSHEAR ESCAPE MANEUVER",
        "aircraft_type": "Universal Transport Category",
        "severity": "CRITICAL",
        "color": "RED",
        "condition": "Red WINDSHEAR warning on PFD, GPWS audio 'WINDSHEAR! WINDSHEAR!', uncontrolled airspeed variations > 15 kts, vertical speed shifts > 500 fpm, pitch attitude shifts > 5°.",
        "memory_items": [
            {
                "id": 1,
                "action": "Thrust Levers",
                "instruction": "ADVANCE AGGRESSIVELY TO MAXIMUM TAKEOFF / GO-AROUND (TOGA) THRUST."
            },
            {
                "id": 2,
                "action": "Autopilot & Autothrottle",
                "instruction": "DISCONNECT BOTH."
            },
            {
                "id": 3,
                "action": "Pitch Attitude",
                "instruction": "PULL TO ROTATION TARGET (+15° or PITCH LIMIT INDICATOR / STICK SHAKER)."
            },
            {
                "id": 4,
                "action": "Configuration",
                "instruction": "DO NOT CHANGE FLAPS OR LANDING GEAR UNTIL CLEAR OF WINDSHEAR."
            }
        ],
        "reference_items": [
            "Maintain pitch just below stick shaker onset.",
            "Accept airspeed loss down to stall margin in order to arrest descent.",
            "Do not retract landing gear (gear doors create additional drag during cycling).",
            "Report windshear to ATC once safely in climb."
        ],
        "target_physics": {
            "pitch_target": "+15.0° (or PLI pitch limit indicator)",
            "thrust_target": "MAX TOGA / FULL FORWARD",
            "speed_target": "Do not chase airspeed; maintain pitch attitude to survive microburst"
        },
        "accident_context": {
            "flight": "Delta Air Lines Flight 191 (Dallas Fort Worth, 1985)",
            "aircraft": "Lockheed L-1011 TriStar",
            "failure_mode": "Severe thunderstorm microburst on final approach produced violent headwind-to-tailwind shear and downdrafts.",
            "how_qrh_helps": "Taught the modern world that climbing out of a microburst requires maximum thrust and flying directly on the pitch limit shaker margin, without touching gear or flaps."
        },
        "mayday_phraseology": "TOWER, [Callsign], EXECUTING WINDSHEAR ESCAPE MANEUVER, CLIMBING STRAIGHT AHEAD."
    }
}


def get_all_scenarios():
    """Returns summaries of all pre-indexed emergency scenarios."""
    scenarios = []
    for key, data in QRH_PROCEDURES.items():
        scenarios.append({
            "code": key,
            "title": data["title"],
            "aircraft_type": data["aircraft_type"],
            "severity": data["severity"],
            "color": data["color"],
            "condition": data["condition"],
            "accident_link": data["accident_context"]["flight"]
        })
    return scenarios


def get_procedure_by_code(code):
    """Retrieve full QRH procedure dictionary by exact key code."""
    return QRH_PROCEDURES.get(code.upper())
