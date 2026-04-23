"""
Claude API Bulk Content Generator
Reads topics from a CSV file and generates LinkedIn posts for multiple audiences
using the Claude API. Includes error handling and rate limiting.
"""

import csv
import os
import sys
import time
from pathlib import Path
from anthropic import Anthropic, APIError, RateLimitError

MODEL = "claude-sonnet-4-5"
MAX_TOKENS = 600
REQUEST_DELAY_SECONDS = 1.2  # rate limit cushion
MAX_RETRIES = 3

AUDIENCES = ["executives", "developers", "marketers"]

PROMPT_TEMPLATE = (
    "Write a LinkedIn post about: {topic}\n"
    "Target audience: {audience}\n"
    "Requirements: 120-180 words, conversational tone, one clear takeaway, "
    "no hashtags, no emojis. Return only the post text."
)


def generate_post(client: Anthropic, topic: str, audience: str) -> str:
    prompt = PROMPT_TEMPLATE.format(topic=topic, audience=audience)
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            message = client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text.strip()
        except RateLimitError:
            wait = 2 ** attempt
            print(f"  rate limited, retrying in {wait}s...", file=sys.stderr)
            time.sleep(wait)
        except APIError as e:
            print(f"  API error on attempt {attempt}: {e}", file=sys.stderr)
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("exhausted retries")


def main(input_csv: str, output_dir: str) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit("ANTHROPIC_API_KEY environment variable is required")

    client = Anthropic(api_key=api_key)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    with open(input_csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    total = len(rows) * len(AUDIENCES)
    done = 0
    for row in rows:
        topic = row["topic"].strip()
        slug = topic.lower().replace(" ", "_")[:40]
        for audience in AUDIENCES:
            done += 1
            print(f"[{done}/{total}] {topic} -> {audience}")
            post = generate_post(client, topic, audience)
            filename = out_path / f"{slug}__{audience}.txt"
            filename.write_text(post, encoding="utf-8")
            time.sleep(REQUEST_DELAY_SECONDS)

    print(f"\nDone. {total} posts written to {out_path.resolve()}")


if __name__ == "__main__":
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "topics.csv"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "output"
    main(csv_path, out_dir)
