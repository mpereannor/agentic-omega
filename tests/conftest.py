import os

# Provide a placeholder key so the guardrails OpenAI client initialises
# without a real credential. Tests that call private helpers never trigger
# guardrails, so no actual API call is made with this key.
os.environ.setdefault("OPENAI_API_KEY", "sk-test-placeholder")
