
import re


# ============================================================
# 1. SCAM INDICATORS WITH WEIGHTED SCORES
# ============================================================

SCAM_INDICATORS = {

    "payment_request": {
        "keywords": [
            "registration fee",
            "security deposit",
            "pay money",
            "advance payment",
            "processing fee",
            "pay to apply",
            "training fee",
            "application fee",
            "interview fee",
            "joining fee",
        ],
        "reason": "Money or fee requested from job applicant",
        "weight": 35
    },

    "sensitive_information": {
        "keywords": [
            "otp",
            "one time password",
            "share your otp",
            "bank details",
            "bank account details",
            "card details",
            "cvv",
            "upi pin",
        ],
        "reason": "Sensitive banking or authentication information requested",
        "weight": 60
    },

    "no_interview": {
        "keywords": [
            "no interview",
            "without interview",
            "direct selection without interview",
        ],
        "reason": "Job selection without an interview",
        "weight": 25
    },

    "guaranteed_selection": {
        "keywords": [
            "guaranteed job",
            "100% guaranteed",
            "guaranteed selection",
            "instant selection",
            "immediate joining guaranteed",
        ],
        "reason": "Unrealistic guaranteed job or selection promise",
        "weight": 25
    },

    "urgency_pressure": {
        "keywords": [
            "limited vacancies",
            "apply immediately",
            "act now",
            "limited time",
            "don't miss",
            "hurry up",
            "last date today",
        ],
        "reason": "Urgency or pressure tactics detected",
        "weight": 10
    },

    "suspicious_contact": {
        "keywords": [
            "contact only on whatsapp",
            "whatsapp only",
            "telegram only",
        ],
        "reason": "Unusual or restricted communication channel",
        "weight": 10
    },

    "suspicious_training": {
        "keywords": [
            "pay for job training",
            "mandatory paid training",
            "training payment required",
        ],
        "reason": "Mandatory paid training requirement",
        "weight": 30
    },

}


# ============================================================
# 2. KEYWORD MATCHING FUNCTION
# ============================================================

def contains_keyword(text, keyword):

    pattern = (
        r"(?<!\w)"
        + re.escape(keyword).replace(r"\ ", r"\s+")
        + r"(?!\w)"
    )

    return bool(re.search(pattern, text, re.IGNORECASE))


# ============================================================
# 3. MAIN SCAM DETECTION FUNCTION
# ============================================================

def detect_scam(text):

    if not isinstance(text, str) or not text.strip():

        return 0, "Low Risk", []


    text_lower = text.lower()

    detected_reasons = []

    total_score = 0


    # ========================================================
    # 4. DETECT UNIQUE SCAM INDICATORS
    # ========================================================

    for indicator_id, indicator in SCAM_INDICATORS.items():

        matched = any(
            contains_keyword(text_lower, keyword)
            for keyword in indicator["keywords"]
        )

        if matched:

            total_score += indicator["weight"]

            detected_reasons.append(indicator["reason"])


    # ========================================================
    # 5. CALCULATE FINAL RISK SCORE
    # ========================================================

    score = min(total_score, 100)


    # ========================================================
    # 6. CLASSIFY RISK LEVEL
    # ========================================================

    if score >= 60:

        risk = "High Risk"

    elif score >= 25:

        risk = "Medium Risk"

    else:

        risk = "Low Risk"


    # ========================================================
    # 7. RETURN RESULTS
    # ========================================================

    return score, risk, detected_reasons


# ============================================================
# 8. TESTING
# ============================================================

if __name__ == "__main__":

    sample_job = """
    Congratulations! You are selected for this job.

    Pay registration fee and security deposit.
    No interview required.
    Share your OTP immediately.
    """

    score, risk, reasons = detect_scam(sample_job)

    print("JOBSHIELD AI SCAM DETECTION")
    print("---------------------------")

    print("Risk Score:", score)
    print("Risk Level:", risk)

    print("\nDetected Reasons:")

    if reasons:

        for reason in reasons:
            print("-", reason)

    else:

        print("No suspicious indicators detected.")
