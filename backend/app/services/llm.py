import os
from typing import Optional

from groq import Groq
from dotenv import load_dotenv


# =========================================================
# LOAD ENV VARIABLES
# =========================================================

load_dotenv()

GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is not set in environment variables."
    )


# =========================================================
# INITIALIZE CLIENT
# =========================================================

client = Groq(api_key=GROQ_API_KEY)


# =========================================================
# SETTINGS
# =========================================================

MODEL_NAME = "llama-3.3-70b-versatile"

TEMPERATURE = 0.1

MAX_TOKENS = 700

REQUEST_TIMEOUT = 60


# =========================================================
# SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
You are a document-grounded AI assistant.

STRICT RULES:
- ONLY answer using the provided context
- NEVER use outside knowledge
- NEVER hallucinate facts
- If the answer is not found in the context, say:
  "The information was not found in the uploaded documents."

ANSWER STYLE:
- concise
- factual
- well-structured
- cite sources naturally when available
- avoid speculation
- avoid repetition
"""


# =========================================================
# MAIN LLM FUNCTION
# =========================================================

def ask_llm(prompt: str) -> str:
    """
    Production-grade Groq LLM interface.

    Expects:
    - fully assembled prompt
    - grounded retrieval context
    """

    if not prompt or not prompt.strip():

        return (
            "No valid prompt was provided."
        )

    try:

        response = client.chat.completions.create(

            model=MODEL_NAME,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT.strip()
                },
                {
                    "role": "user",
                    "content": prompt.strip()
                }
            ],

            temperature=TEMPERATURE,

            max_tokens=MAX_TOKENS,

            timeout=REQUEST_TIMEOUT
        )

        # =====================================================
        # SAFE RESPONSE EXTRACTION
        # =====================================================

        if (
            response
            and response.choices
            and len(response.choices) > 0
        ):

            content = response.choices[0].message.content

            if content:
                return content.strip()

        return (
            "The model did not return a valid response."
        )

    except Exception as e:

        print(f"[LLM ERROR]: {e}")

        return (
            "An error occurred while generating the response."
        )