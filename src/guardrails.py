import html
import unicodedata

from src.schemas import ResponseSchema

MAX_QUERY_CHARS = 500
DEFAULT_REFUSAL = (
    "I can only answer using verified PaySetu helpdesk policies, "
    "and I could not verify an active policy for this question."
)


def validate_input(query: str, max_chars: int = MAX_QUERY_CHARS) -> tuple[bool, str]:
    """Validate user input before calling the LLM.

    Returns (True, cleaned_query) on success, or (False, error_message) on failure.
    """
    if not isinstance(query, str):
        return False, "Query must be a text string."

    cleaned = unicodedata.normalize("NFKC", query).strip()
    if not cleaned:
        return False, "Query cannot be empty."

    if len(cleaned) > max_chars:
        return False, f"Query is too long (maximum {max_chars} characters)."

    return True, cleaned


def escape_untrusted_query(query: str) -> str:
    """Escape angle brackets and ampersands while keeping quotes readable."""
    return html.escape(query.strip(), quote=False)


def wrap_user_query(query: str) -> str:
    """Wrap escaped untrusted text inside delimiter tags."""
    safe_query = escape_untrusted_query(query)
    return f"<user_query>\n{safe_query}\n</user_query>"


def sanitize_output(parsed: ResponseSchema, valid_ids: set[str]) -> ResponseSchema:
    """Enforce deterministic citation allowlist and abstention rules."""
    allowed = {vid.strip().upper() for vid in valid_ids}

    clean_ids: list[str] = []
    seen: set[str] = set()
    for raw_id in parsed.source_ids:
        if not isinstance(raw_id, str):
            continue
        norm_id = raw_id.strip().upper()
        if norm_id in allowed and norm_id not in seen:
            clean_ids.append(norm_id)
            seen.add(norm_id)

    clean_answer = parsed.answer.strip()

    # Case 1: Model abstained -> preserve its localized refusal, force empty citations.
    if not parsed.answered:
        return ResponseSchema(
            reason=parsed.reason.strip(),
            answered=False,
            source_ids=[],
            answer=clean_answer or DEFAULT_REFUSAL,
        )

    # Case 2: Model claimed answered=True, but gave zero valid policy IDs (e.g. only fake P99).
    if not clean_ids:
        return ResponseSchema(
            reason="Guardrail overrode response: no valid active policy IDs cited.",
            answered=False,
            source_ids=[],
            answer=DEFAULT_REFUSAL,
        )

    # Case 3: Valid answer with at least one verified policy ID (any fake IDs stripped).
    return ResponseSchema(
        reason=parsed.reason.strip(),
        answered=True,
        source_ids=clean_ids,
        answer=clean_answer or DEFAULT_REFUSAL,
    )
