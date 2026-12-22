# AERO-QRH // AI Emergency Cockpit Co-Pilot

> **Final Year Aerospace & AI Engineering Project**  
> An intelligent Electronic Flight Bag (EFB) diagnostic co-pilot that synthesizes pilot voice inputs, detects critical in-flight emergencies using **Mistral AI**, isolates mandatory **Recall Memory Items**, models **Aerodynamic Pitch & Power targets**, and provides historical flight safety context.

---

## 🛫 1. The Real Aviation Challenge
In emergency situations, pilots experience extreme stress, alarm fatigue, and sensory overload. In complex modern aircraft, emergencies often present as contradictory instrument indications:
- **Lion Air 610 & Ethiopian 302 (Boeing 737 MAX):** Angle-of-Attack (AOA) failure triggered MCAS, causing continuous uncommanded stabilizer pitch-down. The crew was overwhelmed by stick shakers, airspeed disagree, and altitude disagree alerts, delaying the critical **Runaway Stabilizer memory items**.
- **Alaska Airlines 1282 (Boeing 737-9 MAX, 2024):** Explosive door-plug decompression created extreme noise and wind in the cockpit, making manual paper checklist reading almost impossible.
- **Air France 447 (Airbus A330):** Pitot tube icing caused autopilot disconnect and conflicting stall warnings; failure to adhere to basic **Pitch + Power** resulted in an unrecognized aerodynamic stall from 38,000 ft.

**AERO-QRH** solves this by acting as an objective, hyper-fast virtual co-pilot that transforms natural language/voice symptom reports into instantaneous, prioritized **Recall Items** and standardized **ICAO radiotelephony phraseology**.

---

## ⚡ 2. Key System Features

1. **🎙️ Hands-Free Cockpit Voice Interface (Web Speech API):**
   - Push-to-Talk (PTT) microphone captures pilot voice transmissions (`"Mayday, cabin pressure horn blaring, loud bang, oxygen masks dropped"`).
   - Authoritative text-to-speech audio callouts directly read aloud critical directives.

2. **🤖 Mistral AI Diagnostic Engine:**
   - Ingests free-form cockpit symptoms and cross-references them against Boeing & Airbus Flight Crew Operating Manuals (FCOM).
   - Strict differentiation between **Phase 1: Recall / Memory Items** (immediate actions) and **Phase 2: Reference Items** (secondary checklists).

3. **🚨 Master Annunciator & Cockpit Audio Synthesizer (Web Audio API):**
   - Synthesizes authentic Boeing/Airbus **Master Warning (Cavalry Charge Siren)** and **Master Caution Chimes** in real-time.
   - High-contrast visual annunciator warning lamps.

4. **📐 Aerodynamic Pitch + Power State Guidance:**
   - Golden rule: `Pitch + Power = Performance`.
   - Displays exact pitch angle and engine N1% thrust targets to maintain safe flying attitude even if flight computer sensors are compromised.

5. **🗺️ Tactical Aeronautical Map & Dynamic Glide Range Engine (Leaflet.js):**
   - Calculates the aircraft's **unpowered glide cone** dynamically based on altitude Above Ground Level (AGL) and airframe Lift-to-Drag ratio ($L/D$).
   - Ingests an international airport runway database and evaluates candidate diversion airports.
   - Decomposes live/cached **METAR weather** into Headwind and Crosswind components.
   - **Mistral AI Tactical Briefing:** AI dispatcher issues an authoritative tactical recommendation on which runway to commit to.
   - One-click **"COMMIT DIVERSION"** draws a navigational heading vector, updates the PFD heading bug, and broadcasts an updated ICAO MAYDAY radiotelephony message.

6. **🎛️ Primary Flight Display (PFD) HUD & Telemetry:**
   - Animated artificial horizon (pitch & roll), airspeed tape, altitude tape, and dual CFM LEAP engine N1 synoptics.

7. **📡 ICAO Standard Distress Radiotelephony (MAYDAY / PAN-PAN):**
   - Automatically drafts and speaks standard air traffic control distress calls.

---

## 📂 3. Project Architecture

```text
d:\ARIS/
├── .env                  # Environment variables & Mistral API Key
├── app.py                # Main Flask server & REST API
├── config.py             # Configuration parameters
├── diversion_engine.py   # L/D glide physics, airport DB, METAR parser & Mistral briefing
├── mistral_engine.py     # Mistral AI diagnostic & reasoning pipeline
├── qrh_database.py       # Aviation QRH knowledge base & accident archives
├── requirements.txt      # Project dependencies
├── test_app.py           # Automated unit test suite (7/7 suites passing)
├── static/
│   ├── css/
│   │   └── cockpit.css   # Dark glass cockpit, EFB tabs & tactical map styling
│   └── js/
│       ├── audio_alerts.js # Web Audio API cockpit sirens & speech engine
│       ├── cockpit.js      # Speech-to-text, PFD HUD & UI tab controller
│       └── tactical_map.js # Leaflet map, glide footprint circle & airport markers
└── templates/
    └── index.html        # Glass Cockpit EFB Interface with Map Switcher
```

---

## 🚀 4. How to Run the Application

### 1. Ensure Dependencies are Installed
```bash
pip install -r requirements.txt
```

### 2. Verify Your Mistral API Key in `.env`
Ensure your `d:\ARIS\.env` file has your API key:
```env
MISTRAL_API_KEY=mstrl_...
PORT=5000
FLASK_DEBUG=True
```

### 3. Run the Flask Server
```bash
python app.py
```

### 4. Open in Browser
Open your browser and navigate to:
```text
http://127.0.0.1:5000
```

---

## 🎯 5. How to Demonstrate for Your Final Year Project Review

1. **Hands-free Voice Test:**
   - Click the **🎙️ PTT MIC** button and speak:  
     *"Uncommanded nose-down trim, pitch trim wheel spinning rapidly, high control column force."*
   - Watch the system immediately sound the Master Warning siren, flash the red annunciator, announce *"RUNAWAY STABILIZER"*, and display the memory items (AP Disconnect, AT Disconnect, Stab Trim Cutout to CUTOUT).

2. **Accident Scenarios Quick Injector:**
   - Click any card in the left sidebar (e.g. **Cabin Altitude Decompression - Alaska 1282**, **Unreliable Airspeed - AF447**, or **All Engine Flameout - US Airways 1549**).
   - Observe how the artificial horizon and airspeed/altitude tapes immediately shift to match the flight state.

3. **Checklist Interactivity:**
   - Click each memory item checkbox; hear the confirmation tone and observe the progression counter update until `ALL MEMORY ITEMS SATISFIED ✓`.

4. **ATC Distress Callout:**
   - Click the **Broadcast Distress to ATC** button to hear the synthesized MAYDAY radio callout.
