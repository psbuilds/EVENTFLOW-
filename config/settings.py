# config/settings.py

# -----------------------------
# LLM configuration (Groq only)
# -----------------------------

# Groq model name
GROQ_MODEL = "llama-3.1-8b-instant"


# Controls creativity vs determinism
# 0.0 = very deterministic
# 1.0 = very creative
TEMPERATURE = 0.7

# Optional safety limits (good defaults)
MAX_TOKENS = 512
TIMEOUT_SECONDS = 30

# Preferred day based on event type or naming pattern
EVENT_DAY_PREFERENCE = {
    # High-priority / specific patterns
    "coder of the month": "Saturday",        # ALL COMS to be conducted on a saturday.
}
