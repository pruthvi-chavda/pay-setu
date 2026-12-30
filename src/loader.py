import yaml
from pathlib import Path
from src.config import POLICIES_DIR
from src.schemas import ParserSchema
from datetime import date, datetime
import re


def parse_policies_file(file_path: Path) -> ParserSchema:
    raw = file_path.read_text(encoding="utf-8").strip()

    if not raw.startswith("---"):
        raise ValueError(f"Invalid content (must start with '---'): {file_path.name}")

    parts = raw.split("---", 2)
    if len(parts) != 3:
        raise ValueError(f"Invalid YAML: {file_path.name}")

    _, yaml_body, main_body = parts

    yaml_parsed = yaml.safe_load(yaml_body)
    if not isinstance(yaml_parsed, dict):
        raise ValueError(f"No YAML data found in {file_path.name}")

    policy_id = yaml_parsed.get("id")
    if not isinstance(policy_id, str) or not policy_id.strip():
        raise ValueError(f"Invalid or missing policy ID in {file_path.name}")
    policy_id = policy_id.strip()

    policy_title = yaml_parsed.get("title")
    if not isinstance(policy_title, str) or not policy_title.strip():
        raise ValueError(f"Invalid or missing policy title in {file_path.name}")
    policy_title = policy_title.strip()

    policy_category = yaml_parsed.get("category")
    if not isinstance(policy_category, str) or not policy_category.strip():
        raise ValueError(f"Invalid or missing policy category in {file_path.name}")
    policy_category = policy_category.strip()

    last_updated = yaml_parsed.get("last_updated")
    if isinstance(last_updated, str):
        try:
            last_updated = date.fromisoformat(last_updated.strip())
        except ValueError as exc:
            raise ValueError(f"Invalid ISO date in {file_path.name}") from exc

    if not isinstance(last_updated, date) or isinstance(last_updated, datetime):
        raise ValueError(f"Invalid or missing last_updated date in {file_path.name}")

    def compact_markdown(text: str, policy_title: str) -> str:
        text = text.replace("\r\n", "\n").strip()
        lines = text.splitlines()

        if lines and lines[0].lstrip().startswith("# "):
            h1 = lines[0].lstrip()[2:].strip().lower()
            if policy_title.lower() in h1:
                lines = lines[1:]

        cleaned = []
        for line in lines:
            line = line.rstrip()
            if line.lstrip().startswith("|"):
                line = re.sub(r"[ \t]*\|[ \t]*", "|", line)
                line = re.sub(r"-{4,}", "---", line)
            line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
            cleaned.append(line)

        return re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned)).strip()

    cleaned_main_body = compact_markdown(text=main_body, policy_title=policy_title)

    if not cleaned_main_body:
        raise ValueError(f"Empty policy body in {file_path.name}")

    return ParserSchema(
        policy_id=policy_id,
        policy_title=policy_title,
        policy_category=policy_category,
        last_updated=last_updated,
        content=cleaned_main_body,
    )


def load_policies(path: Path) -> tuple[set[str], list[ParserSchema]]:
    seen_ids = set()
    files = []
    if not path.exists():
        raise FileNotFoundError(f"Policies directory not found: {path}")

    if not path.is_dir():
        raise NotADirectoryError(f"Expected a directory: {path}")

    md_files = sorted(path.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"No Markdown policy files found in: {path}")

    for file in md_files:
        policy_obj = parse_policies_file(file)

        if policy_obj.policy_id in seen_ids:
            raise ValueError(
                f"Duplicate policy ID '{policy_obj.policy_id}' in {file.name}"
            )

        seen_ids.add(policy_obj.policy_id)
        files.append(policy_obj)

    files.sort(key=lambda p: (-p.last_updated.toordinal(), p.policy_id))

    return seen_ids, files


if __name__ == "__main__":
    valid_ids, policies = load_policies(POLICIES_DIR)
    assert len(valid_ids) == len(policies) == 36
    print(
        f"Loaded {len(policies)} policies | First: {policies[0].policy_id} ({policies[0].last_updated})"
    )
