from src.config import EVAL_DIR
from pathlib import Path
from src.llm_client import generate_answer,CooldownError
import csv
import time
import json
USER_QUESTIONS = EVAL_DIR / "paysetu_user_queries.csv"
OUTPUT_CSV = EVAL_DIR / "results.csv"


def evaluate_questions():
    fieldnames = [
        "query_id",
        "question",
        "reason",
        "answered",
        "source_ids",
        "answer",
        "model_used",
        "used_fallback",
        "failed_models",
        "prompt_tokens",
        "cached_tokens",
        "cache_hit_pct",
        "completion_tokens",
        "reasoning_tokens",
        "latency_ms",
        "cost_usd",
        "cost_inr",
        "cache_savings_inr",
        "pricing_known",
    ]
    completed_ids = set()
    if OUTPUT_CSV.exists() and OUTPUT_CSV.stat().st_size > 0:
        with open(OUTPUT_CSV, "r", newline="", encoding="utf-8-sig") as existing_file:
            existing_reader = csv.DictReader(existing_file)

            for existing_row in existing_reader:
                if existing_row.get("query_id"):
                    completed_ids.add(existing_row["query_id"])

    print(f"Already completed: {len(completed_ids)} queries")

    with open(USER_QUESTIONS, "r", newline="", encoding="utf-8-sig") as infile,open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as outfile:

        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)

        if not OUTPUT_CSV.exists() or OUTPUT_CSV.stat().st_size == 0:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            outfile.flush()
        # print("CSV headers:", reader.fieldnames)

        for row in reader:

            query_id = row["query_id"]
            query = row["query"]

            if query_id in completed_ids:
                print(f"Skipping {query_id}: Already completed")
                continue

            print(f"Processing {query_id}: {query}")

            try:
                result = generate_answer(query)

            except CooldownError as exc:
                wait_time = (exc.retry_after or 60) + 2

                print(
                    f"Cooldown detected for {query_id}. "
                    f"Waiting {wait_time} seconds before retry."
                )

                time.sleep(wait_time)

                # Retry only once. A second failure propagates.
                result = generate_answer(query)

            # Extract parsed response
            parsed = result["parsed"]
            telemetry = result

            print(
                f"Model: {telemetry.get('model', 'unknown')} | "
                f"Fallback: {result.get('used_fallback', False)} | "
                f"Cached tokens: {telemetry.get('cached_tokens', 0)} | "
                f"Cache hit: {telemetry.get('cache_hit_pct', 0)}% | "
                f"Latency: {telemetry.get('latency_ms', 0)} ms"
            )

            output_row = {
                "query_id": query_id,
                "question": query,
                "reason": parsed.reason,
                "answered": parsed.answered,
                "source_ids": ",".join(parsed.source_ids),
                "answer": parsed.answer,

                "model_used": telemetry.get("model", ""),
                "used_fallback": result.get("used_fallback", False),
                "failed_models": json.dumps(result.get("failed_models", []),ensure_ascii=False),

                "prompt_tokens": telemetry.get("prompt_tokens", 0),
                "cached_tokens": telemetry.get("cached_tokens", 0),
                "cache_hit_pct": telemetry.get("cache_hit_pct", 0),
                "completion_tokens": telemetry.get("completion_tokens", 0),
                "reasoning_tokens": telemetry.get("reasoning_tokens", 0),

                "latency_ms": telemetry.get("latency_ms", 0),
                "cost_usd": telemetry.get("cost_usd", 0),
                "cost_inr": telemetry.get("cost_inr", 0),
                "cache_savings_inr": telemetry.get("cache_savings_inr", 0),
                "pricing_known": telemetry.get("pricing_known", False),
            }
            writer.writerow(output_row)
            outfile.flush()

            completed_ids.add(query_id)

            print(f"Completed {query_id}")

            if telemetry.get("cached_tokens", 0) == 0:
                print("No cached tokens. Waiting 62 seconds.")
                time.sleep(62)
            else:
                print("Cached tokens detected. Waiting 7 seconds.")
                time.sleep(7)
    print(f"\nEvaluation finished. Total saved: {len(completed_ids)}")                

if __name__ == "__main__":
    evaluate_questions()
# py -m eval.run_eval