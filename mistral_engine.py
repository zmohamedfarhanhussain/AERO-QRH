import json
import re
from mistralai.client import Mistral
from config import Config
from qrh_database import QRH_PROCEDURES, get_procedure_by_code

class MistralQRHEngine:
    def __init__(self):
        self.api_key = Config.MISTRAL_API_KEY
        self.client = None
        if self.api_key:
            try:
                self.client = Mistral(api_key=self.api_key)
            except Exception as e:
                print(f"[Mistral Engine] Client init error: {e}")

    def _clean_json_response(self, text: str) -> dict:
        """Strip markdown fences and parse JSON safely."""
        text = text.strip()
        # Remove ```json and ``` fences if present
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
        text = re.sub(r"\s*```$", "", text, flags=re.MULTILINE)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Fallback regex extraction of JSON object
            match = re.search(r"(\{.*\})", text, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            raise

    def diagnose_emergency(self, pilot_input: str, aircraft_model: str = "Commercial Jet") -> dict:
        """
        Analyzes pilot voice/text emergency symptoms using Mistral AI.
        Returns prioritized memory recall items, secondary checklist,
        flight physics targets, accident cross-reference, and ICAO Mayday radiotelephony.
        """
        # First check fast keyword match against verified QRH database
        direct_match = self._check_local_qrh(pilot_input)
        
        # Build prompt incorporating official aviation QRH standards
        system_prompt = (
            "You are an expert Airline Senior Flight Instructor and Experimental Test Pilot "
            "acting as an AI Emergency QRH (Quick Reference Handbook) Co-Pilot in a modern jet cockpit.\n"
            "Your highest priority is AVIATION SAFETY: AVITATE, NAVIGATE, COMMUNICATE.\n"
            "In emergencies, pilots face sensory overload. You must provide immediate, razor-sharp, "
            "unambiguous directives. Differentiate strictly between:\n"
            "1. RECALL/MEMORY ITEMS: The immediate actions the pilot must execute immediately without looking at books.\n"
            "2. REFERENCE ITEMS: Secondary checklists once the aircraft is stabilized.\n"
            "3. TARGET FLIGHT PHYSICS: Basic Pitch & Power attitudes (Pitch + Power = Performance).\n"
            "4. HISTORICAL ACCIDENT LESSON: Cite real civil aviation accidents (e.g. Lion Air 610, AF447, Alaska 1282, Helios 522) "
            "to explain how this checklist prevents catastrophe.\n"
            "5. ATC MAYDAY/PAN-PAN PHRASEOLOGY: Standard ICAO radiotelephony distress message.\n\n"
            "YOU MUST ALWAYS OUTPUT PURE JSON ONLY (No markdown formatting around the JSON, no commentary)."
        )

        user_content = f"""
AIRCRAFT CONTEXT: {aircraft_model}
PILOT IN-FLIGHT EMERGENCY SYMPTOMS REPORTED:
"{pilot_input}"

Analyze these symptoms and output a JSON object with EXACTLY this structure:
{{
    "emergency_title": "UPPERCASE SHORT EMERGENCY TITLE",
    "matched_code": "CODE_NAME_OR_CUSTOM",
    "severity": "CRITICAL" or "CAUTION",
    "urgency_level": "RED" or "AMBER",
    "primary_diagnosis": "Direct explanation of what is failing in the aircraft",
    "voice_announcement": "Short, clear 8-15 word cockpit aural voice alert for co-pilot to announce immediately",
    "memory_items": [
        {{"id": 1, "action": "Control / Switch Name", "instruction": "Imperative action verb + target state"}}
    ],
    "secondary_checklist": [
        "Step 1 secondary action...",
        "Step 2 secondary action..."
    ],
    "target_physics": {{
        "pitch_target": "Exact degrees nose up/down target",
        "thrust_target": "N1 percentage or Idle or TOGA",
        "speed_target": "Safe airspeed target in knots or Mach"
    }},
    "historical_accident": {{
        "flight": "Accident flight name & year",
        "aircraft": "Aircraft type",
        "lesson_learned": "How this exact emergency procedure prevents the disaster"
    }},
    "atc_mayday_callout": "MAYDAY MAYDAY MAYDAY or PAN-PAN callout standard ICAO text"
}}
"""

        # Call Mistral AI if available
        if self.client:
            models_to_try = [Config.MISTRAL_MODEL, Config.FALLBACK_MODEL]
            for model_name in models_to_try:
                try:
                    response = self.client.chat.complete(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_content}
                        ],
                        temperature=0.1,  # Low temperature for deterministic safety instructions
                        response_format={"type": "json_object"}
                    )
                    content = response.choices[0].message.content
                    parsed_json = self._clean_json_response(content)
                    parsed_json["ai_generated"] = True
                    parsed_json["model_used"] = model_name
                    return parsed_json
                except Exception as e:
                    print(f"[Mistral Engine] Model {model_name} failed: {e}")
                    continue

        # If Mistral fails or offline, return local QRH procedure
        if direct_match:
            return self._format_local_qrh_as_response(direct_match, "Offline High-Confidence QRH Match")

        # Fallback default emergency structure
        return self._format_generic_fallback(pilot_input)

    def _check_local_qrh(self, text: str):
        """Keyword heuristic to match against the offline QRH knowledge base."""
        t = text.lower()
        if any(w in t for w in ["runaway", "stabilizer", "trim wheel", "mcas", "uncommanded pitch", "nose down trim"]):
            return QRH_PROCEDURES["RUNAWAY_STABILIZER"]
        if any(w in t for w in ["cabin alt", "decompression", "oxygen mask", "loss of pressure", "loud bang", "door plug", "depressurization"]):
            return QRH_PROCEDURES["CABIN_ALTITUDE_DECOMPRESSION"]
        if any(w in t for w in ["unreliable airspeed", "pitot", "airspeed disagree", "frozen probe", "speed mismatch", "stall warning"]):
            return QRH_PROCEDURES["AIRSPEED_UNRELIABLE"]
        if any(w in t for w in ["engine fire", "severe damage", "fire bell", "engine burn", "flames from engine", "engine 1 fire", "engine 2 fire"]):
            return QRH_PROCEDURES["ENGINE_FIRE_SEVERE_DAMAGE"]
        if any(w in t for w in ["dual engine", "all engine", "both engines failed", "volcanic ash", "flameout", "bird strike both", "gliding"]):
            return QRH_PROCEDURES["DUAL_ENGINE_FAILURE"]
        if any(w in t for w in ["smoke", "fumes", "electrical fire", "burning odor", "avionics smoke"]):
            return QRH_PROCEDURES["SMOKE_FIRE_OR_FUMES"]
        if any(w in t for w in ["windshear", "microburst", "downdraft on final", "wind shear"]):
            return QRH_PROCEDURES["WINDSHEAR_ESCAPE"]
        return None

    def _format_local_qrh_as_response(self, proc: dict, note: str = "") -> dict:
        return {
            "emergency_title": proc["title"],
            "matched_code": "LOCAL_QRH_VERIFIED",
            "severity": proc["severity"],
            "urgency_level": proc["color"],
            "primary_diagnosis": proc["condition"],
            "voice_announcement": f"WARNING. {proc['title']}. EXECUTE MEMORY ITEMS IMMEDIATELY.",
            "memory_items": proc["memory_items"],
            "secondary_checklist": proc["reference_items"],
            "target_physics": proc["target_physics"],
            "historical_accident": {
                "flight": proc["accident_context"]["flight"],
                "aircraft": proc["accident_context"]["aircraft"],
                "lesson_learned": proc["accident_context"]["how_qrh_helps"]
            },
            "atc_mayday_callout": proc["mayday_phraseology"],
            "ai_generated": False,
            "engine_note": note
        }

    def _format_generic_fallback(self, pilot_input: str) -> dict:
        return {
            "emergency_title": "NON-NORMAL IN-FLIGHT ANOMALY",
            "matched_code": "GENERAL_EMERGENCY",
            "severity": "CRITICAL",
            "urgency_level": "AMBER",
            "primary_diagnosis": f"Unidentified abnormal condition reported: '{pilot_input}'",
            "voice_announcement": "CAUTION. MAINTAIN AIRPLANE CONTROL. ANALYZE SENSORS AND ANNOUNCE INTENTIONS.",
            "memory_items": [
                {"id": 1, "action": "Aviate First", "instruction": "MAINTAIN AIRCRAFT CONTROL AND SAFE ATTITUDE."},
                {"id": 2, "action": "Autopilot & Autothrottle", "instruction": "VERIFY STATUS; DISCONNECT IF BEHAVING ERRATICALLY."},
                {"id": 3, "action": "Airspeed & Altitude", "instruction": "MAINTAIN CURRENT SAFE LEVEL OR BEST GLIDE SPEED."},
                {"id": 4, "action": "Sensors & Annunciators", "instruction": "SCAN MASTER CAUTION/WARNING LIGHTS."}
            ],
            "secondary_checklist": [
                "Cross-check Standby Flight Display with primary screens.",
                "Review System Synoptic Pages (Hydraulics, Electrics, Fuel, Flight Controls).",
                "Declare emergency with ATC (PAN-PAN or MAYDAY) if flight safety is compromised."
            ],
            "target_physics": {
                "pitch_target": "+3° to +5° safe level pitch",
                "thrust_target": "Set 65% - 75% N1 steady thrust",
                "speed_target": "Safe maneuver speed (220 - 250 kts)"
            },
            "historical_accident": {
                "flight": "Aviation Golden Rule (ICAO)",
                "aircraft": "Transport Category",
                "lesson_learned": "Aviate, Navigate, Communicate. Never allow secondary troubleshooting to distract from flying the airplane."
            },
            "atc_mayday_callout": "PAN-PAN, PAN-PAN, PAN-PAN. [Callsign], EXPERIENCING ABNORMAL IN-FLIGHT INDICATION, REQUEST STRAIGHT-IN VECTORS.",
            "ai_generated": False
        }
