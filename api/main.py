from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse,FileResponse
from src.llm_client import generate_answer,CooldownError
from src.schemas import UserQuery
from src.config import INDEX_FILE
app = FastAPI(title="PaySetu UPI Helpdesk Bot")

@app.get("/", include_in_schema=False)
def serve_frontend():
    if not INDEX_FILE.is_file():
        raise HTTPException(status_code=404, detail="frontend/index.html not found")
    return FileResponse(INDEX_FILE)


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "PaySetu UPI Helpdesk Bot"}

@app.exception_handler(CooldownError)
async def cooldown_exception_handler(request, exc: CooldownError):

    if exc.retry_after is not None:
        return JSONResponse(
            status_code=503,
            content={
                "detail": str(exc),
                "retry_after": exc.retry_after
            },
            headers={
                "Retry-After": str(exc.retry_after)
            }
        )

    return JSONResponse(
        status_code=502,
        content={
            "detail": str(exc)
        }
    )

@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):

    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)}
    )

@app.post("/ask")
def ask_questions(request:UserQuery):
    
    query = request.query
    response = generate_answer(user_query = query)

    parsed = response["parsed"]

    return {

        "answered": parsed.answered,
        "source_ids": parsed.source_ids,
        "answer": parsed.answer,
        "reason": parsed.reason,
        "model": response["model"],
        "used_fallback": response["used_fallback"],
        "prompt_tokens": response["prompt_tokens"],
        "cached_tokens": response["cached_tokens"],
        "cache_hit_pct": response["cache_hit_pct"],
        "completion_tokens": response["completion_tokens"],
        "reasoning_tokens": response["reasoning_tokens"],
        "latency_ms": response["latency_ms"],
        "cost_usd": response["cost_usd"],
        "cost_inr": response["cost_inr"],
        "cache_savings_inr": response["cache_savings_inr"],
        "pricing_known": response["pricing_known"]
    }
