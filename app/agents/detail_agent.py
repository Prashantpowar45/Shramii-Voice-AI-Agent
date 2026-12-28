import re

class DetailAgent:
    """Lightweight bilingual extractor with conservative ambiguity handling."""
    def extract(self, text: str) -> dict:
        raw = (text or "").strip()
        low = raw.lower()
        urgent = any(k in low for k in ["burning", "smell of gas", "smoke", "sparking", "आग", "जळण्याचा वास", "धूर"])
        appliance = next((a for a in ["washing machine", "refrigerator", "fridge", "ac", "air conditioner", "microwave", "गीझर", "वॉशिंग मशीन", "फ्रिज"] if a in low), None)
        slot = None
        slot_patterns = [(r"\b(morning|मॉर्निंग|सकाळी)\b", "morning"), (r"\b(afternoon|दुपारी)\b", "afternoon"), (r"\b(evening|सायंकाळी|संध्याकाळी)\b", "evening")]
        for pattern, value in slot_patterns:
            if re.search(pattern, low): slot=value; break
        vague = any(k in low for k in ["maybe", "sometime", "कधीतरी", "बहुतेक", "maybe after lunch", "after lunch maybe"])
        landmark_match = re.search(r"(?:near|behind|opposite|जवळ|समोर|मागे)\s+([A-Za-z0-9 ,'-]{3,50})", raw, re.I)
        problem = raw if raw else None
        missing=[]
        if not appliance: missing.append("appliance")
        if not problem: missing.append("problem")
        if not landmark_match: missing.append("address_landmark")
        if not slot or vague: missing.append("preferred_time_slot")
        return {"appliance": appliance, "problem_description": problem, "address_landmark": landmark_match.group(1).strip() if landmark_match else None, "preferred_time_slot": slot, "urgent": urgent, "ambiguous": vague or not slot, "missing_fields": missing, "source_text": raw}
