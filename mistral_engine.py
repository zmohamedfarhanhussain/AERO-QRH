import json
import re
from mistralai.client import Mistral
from config import Config
from qrh_database import QRH_PROCEDURES, get_procedure_by_code
from qrh_retriever import QRHRetriever

class MistralQRHEngine:
    def __init__(self):
        self.api_key = Config.MISTRAL_API_KEY
        self.client = None
        if self.api_key:
            try:
                self.client = Mistral(api_key=self.api_key)
            except Exception as e:
                print(f"[Mistral Engine] Client init error: {e}")
        self.retriever = QRHRetriever()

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

    def _classify_emergency(self, pilot_input: str, aircraft_model: str, retrieved: list[dict], model_name: str) -> dict:
        """Step A: Decide if pilot symptoms match a retrieved QRH code or NONE (no checklist steps shown)."""
        candidates = "\n\n".join(
            f"CODE: {h['code']}\n"
            f"TITLE: {QRH_PROCEDURES[h['code']]['title']}\n"
            f"SYMPTOMS: {QRH_PROCEDURES[h['code']]['condition']}"
            for h in retrieved
        )
        prompt = f"""AIRCRAFT: {aircraft_model}
PILOT REPORT: "{pilot_input}"

CANDIDATE VERIFIED EMERGENCIES (NO CHECKLISTS SHOWN):
{candidates}

Pick the matching CODE ONLY if the pilot's report genuinely describes that exact failure.
If none of them fit, return "NONE". Output pure JSON only:
{{
  "matched_code": "<EXACT_CODE or NONE>",
  "primary_diagnosis": "One clear sentence explaining what is failing",
  "voice_announcement": "Short 8-15 word cockpit aural alert"
}}"""
        response = self.client.chat.complete(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are an airline safety classifier. Be strict: never force an unrelated emergency code. Output pure JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
            response_format={"type": "json_object"},
        )
        return self._clean_json_response(response.choices[0].message.content)

    def _generate_custom_response(self, pilot_input: str, aircraft_model: str, model_name: str) -> dict:
        """Step B (out-of-book): Generate conservative guidance with ZERO unrelated QRH pages in the prompt."""
        system_prompt = (
            "You are an expert Airline Senior Flight Instructor and Experimental Test Pilot "
            "acting as an AI Emergency QRH (Quick Reference Handbook) Co-Pilot in a modern jet cockpit.\n"
            "Your highest priority is AVIATION SAFETY: AVITATE, NAVIGATE, COMMUNICATE.\n"
            "This emergency is NOT in the local verified checklist book. Provide conservative, accurate "
            "guidance specific ONLY to the reported failure — do not borrow steps from unrelated emergencies.\n"
            "YOU MUST ALWAYS OUTPUT PURE JSON ONLY (No markdown formatting around the JSON, no commentary)."
        )
        user_content = f"""
AIRCRAFT CONTEXT: {aircraft_model}
PILOT IN-FLIGHT EMERGENCY SYMPTOMS REPORTED:
"{pilot_input}"

Analyze these symptoms and output a JSON object with EXACTLY this structure:
{{
    "emergency_title": "UPPERCASE SHORT EMERGENCY TITLE",
    "matched_code": "CUSTOM",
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
        "pitch_target": "Safe attitude target",
        "thrust_target": "Safe thrust setting",
        "speed_target": "Safe airspeed target in knots or Mach"
    }},
    "historical_accident": {{
        "flight": "Accident flight name & year (or ICAO general lesson)",
        "aircraft": "Aircraft type",
        "lesson_learned": "How this procedure prevents disaster"
    }},
    "atc_mayday_callout": "MAYDAY MAYDAY MAYDAY or PAN-PAN callout standard ICAO text"
}}
"""
        response = self.client.chat.complete(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
        )
        return self._clean_json_response(response.choices[0].message.content)

    def diagnose_emergency(self, pilot_input: str, aircraft_model: str = "Commercial Jet") -> dict:
        """
        Two-step RAG pipeline:
        1. Retrieve top 2 candidate QRH procedures (symptom-focused search).
        2. Classify STRICTLY from titles + symptoms (no checklist text shown, zero leakage).
        3. Fetch exact official checklist from Python for verified matches, or generate
           clean CUSTOM guidance with zero unrelated pages in the prompt.
        """
        # Fast keyword match kept only for offline fallback
        direct_match = self._check_local_qrh(pilot_input)

        # RAG Step 1 (Retrieve): ask the Librarian for the top 2 candidate pages
        retrieved = []
        if self.client:
            try:
                retrieved = self.retriever.search(pilot_input, top_k=2)
            except Exception as e:
                print(f"[RAG Retriever] Search failed: {e}")

        rag_matches = [
            {"code": h["code"], "title": h["title"], "score": h["score"]}
            for h in retrieved
        ]

        # Call Mistral AI if available
        if self.client:
            models_to_try = [Config.MISTRAL_MODEL, Config.FALLBACK_MODEL]
            for model_name in models_to_try:
                try:
                    # Step A: Classify without showing any checklist steps
                    classification = {}
                    if retrieved:
                        classification = self._classify_emergency(
                            pilot_input, aircraft_model, retrieved, model_name
                        )
                    matched_code = str(classification.get("matched_code", "NONE")).upper().strip()

                    # Step B1: Verified in-book match -> pull exact checklist from Python (0% drift)
                    verified_proc = QRH_PROCEDURES.get(matched_code)
                    if verified_proc:
                        result = self._format_local_qrh_as_response(
                            verified_proc, "Verified QRH Match (Two-Step RAG)"
                        )
                        result["matched_code"] = matched_code
                        if classification.get("primary_diagnosis"):
                            result["primary_diagnosis"] = classification["primary_diagnosis"]
                        if classification.get("voice_announcement"):
                            result["voice_announcement"] = classification["voice_announcement"]
                        result["checklist_verified"] = True
                        result["ai_generated"] = True
                        result["model_used"] = model_name
                        result["rag_matches"] = rag_matches
                        return result

                    # Step B2: Out-of-book -> generate CUSTOM advice with NO unrelated pages
                    custom = self._generate_custom_response(pilot_input, aircraft_model, model_name)
                    custom["matched_code"] = "CUSTOM"
                    custom["checklist_verified"] = False
                    custom["ai_generated"] = True
                    custom["model_used"] = model_name
                    custom["rag_matches"] = rag_matches
                    return custom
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
