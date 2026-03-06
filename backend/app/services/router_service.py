import asyncio
import json
import logging
from app.config import settings
from app.schemas import ClassificationResult

logger = logging.getLogger(__name__)

CLASSIFICATION_PROMPT = """You are a message classifier. Determine if this user message requires code generation/modification (escalate to a powerful model) or can be handled by a lightweight model (discussion, planning, questions).

Return ONLY valid JSON with no other text:
{"action": "handle" or "escalate", "reason": "brief reason", "category": "discussion|planning|documentation|coding|debugging|analysis"}

Escalate rules (action="escalate"):
- Writing or modifying code
- Debugging errors or stack traces
- Complex technical analysis
- Architecture decisions requiring code examples
- Any uncertainty about whether code is needed

Handle rules (action="handle"):
- General discussion and questions
- Planning and brainstorming
- Documentation review
- Conversational messages
- Simple factual questions

"""

SYNOPSIS_PROMPT = """Summarize this conversation exchange in 2-3 concise sentences. Capture: key topics discussed, decisions made, current state of work, and any pending items.

Previous synopsis: {previous}

Latest user message:
{user_message}

Latest assistant response (first 800 chars):
{response}

Return ONLY the updated synopsis text, no formatting or labels."""


async def classify_message(content: str, synopsis: str | None = None) -> ClassificationResult:
    """Use Haiku to classify whether a message needs Opus or can stay on Haiku."""
    try:
        prompt = CLASSIFICATION_PROMPT
        if synopsis:
            prompt += f"Conversation context (synopsis of prior exchanges):\n{synopsis}\n\n"
        prompt += f"User message to classify:\n{content}"

        proc = await asyncio.create_subprocess_exec(
            settings.claude_cli_path,
            "-p", prompt,
            "--output-format", "json",
            "--model", settings.default_model_haiku,
            "--permission-mode", "plan",
            "--max-turns", "1",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)

        if proc.returncode != 0:
            logger.warning(f"Classification failed (rc={proc.returncode}): {stderr.decode()}")
            return ClassificationResult(action="escalate", reason="classification failed", category="unknown")

        output = json.loads(stdout.decode())
        # Claude CLI JSON output has a "result" field with the text
        result_text = output.get("result", stdout.decode())

        # Try to parse the JSON from the result
        # The model might wrap it in markdown code blocks
        text = result_text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        parsed = json.loads(text)
        return ClassificationResult(**parsed)

    except (json.JSONDecodeError, KeyError, asyncio.TimeoutError) as e:
        logger.warning(f"Classification parse error: {e}")
        return ClassificationResult(action="escalate", reason="parse error", category="unknown")
    except Exception as e:
        logger.error(f"Classification unexpected error: {e}")
        return ClassificationResult(action="escalate", reason=str(e), category="unknown")


async def generate_synopsis(
    user_message: str,
    response_text: str,
    previous_synopsis: str | None = None,
) -> str | None:
    """Generate an updated conversation synopsis using Haiku. Returns None on failure."""
    try:
        prompt = SYNOPSIS_PROMPT.format(
            previous=previous_synopsis or "None (new conversation)",
            user_message=user_message[:500],
            response=response_text[:800],
        )

        proc = await asyncio.create_subprocess_exec(
            settings.claude_cli_path,
            "-p", prompt,
            "--output-format", "json",
            "--model", settings.default_model_haiku,
            "--permission-mode", "plan",
            "--max-turns", "1",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)

        if proc.returncode != 0:
            logger.warning(f"Synopsis generation failed: {stderr.decode()}")
            return None

        output = json.loads(stdout.decode())
        return output.get("result", "").strip() or None

    except Exception as e:
        logger.warning(f"Synopsis generation error: {e}")
        return None


def resolve_model(model_id: str, classification: ClassificationResult | None) -> str:
    """Resolve which model to use.

    If model_id is a full model ID (e.g. 'claude-opus-4-6'), return it directly.
    Legacy tier names ('opus', 'sonnet', 'haiku', 'auto') are mapped for backward compat.
    """
    from app.config import MODEL_INFO, TIER_TO_MODEL

    # Direct model ID — return as-is if valid
    if model_id in MODEL_INFO:
        return model_id

    # Legacy tier mapping
    if model_id in TIER_TO_MODEL:
        mapped = TIER_TO_MODEL[model_id]
        if model_id == "auto":
            # auto mode: use classification to pick model
            if classification and classification.action == "handle":
                return settings.default_model_haiku
            return settings.default_model_opus
        return mapped

    # Fallback to Opus
    return settings.default_model_opus
