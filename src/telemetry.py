from src.config import USD_TO_INR

MODEL_PRICING_PER_1M: dict[str, dict[str, float]] = {
    "openai/gpt-oss-120b": {
        "input": 0.33,
        "cached_input": 0.17,
        "output": 0.71,
    },
    "openai/gpt-oss-20b": {
        "input": 0.17,
        "cached_input": 0.09,
        "output": 0.36,
    },
}

def compute_telemetry(model_name: str,prompt_tokens: int,cached_tokens: int,completion_tokens: int,reasoning_tokens: int,latency_ms: float,usd_to_inr: float = USD_TO_INR,) -> dict:

    safe_prompt = max(prompt_tokens or 0, 0)
    safe_cached = min(max(cached_tokens or 0, 0), safe_prompt)
    fresh_input_tokens = safe_prompt - safe_cached
    safe_completion = max(completion_tokens or 0, 0)
    safe_reasoning = min(max(reasoning_tokens or 0, 0), safe_completion)
    safe_latency_ms = max(latency_ms or 0.0, 0.0)

    cache_hit_pct = round((safe_cached / safe_prompt) * 100, 1) if safe_prompt > 0 else 0.0

    rates = MODEL_PRICING_PER_1M.get(model_name)
    if rates is None:

        return {
            "model": model_name,
            "prompt_tokens": safe_prompt,
            "fresh_input_tokens": fresh_input_tokens,
            "cached_tokens": safe_cached,
            "cache_hit_pct": cache_hit_pct,
            "completion_tokens": safe_completion,
            "reasoning_tokens": safe_reasoning,
            "latency_ms": round(safe_latency_ms, 2),
            "cost_usd": 0.0,
            "cost_inr": 0.0,
            "cache_savings_inr": 0.0,
            "pricing_known": False,
        }

    cost_usd = (
        fresh_input_tokens * rates["input"]
        + safe_cached * rates["cached_input"]
        + safe_completion * rates["output"]
    ) / 1_000_000

    uncached_cost_usd = (
        safe_prompt * rates["input"] + safe_completion * rates["output"]
    ) / 1_000_000
    savings_usd = max(uncached_cost_usd - cost_usd, 0.0)

    return {
        "model": model_name,
        "prompt_tokens": safe_prompt,
        "fresh_input_tokens": fresh_input_tokens,
        "cached_tokens": safe_cached,
        "cache_hit_pct": cache_hit_pct,
        "completion_tokens": safe_completion,
        "reasoning_tokens": safe_reasoning,
        "latency_ms": round(latency_ms, 2),
        "cost_usd": round(cost_usd, 6),
        "cost_inr": round(cost_usd * usd_to_inr, 4),
        "cache_savings_inr": round(savings_usd * usd_to_inr, 4),
        "pricing_known": True,
    }