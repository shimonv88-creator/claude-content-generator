# Claude API Bulk Content Generator

A Python script that reads topics from a CSV file and generates LinkedIn posts
for multiple audiences using the Claude API. Includes error handling, automatic
retries on rate limits, and configurable output directory.

## Features

- Reads topics from a CSV file
- Generates one post per topic per audience (executives, developers, marketers)
- Handles `RateLimitError` with exponential backoff
- Retries transient API errors up to 3 times
- Rate limit cushion between requests
- Saves each post as a separate text file

## Installation

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
```

## Usage

```bash
python generate_posts.py topics.csv output/
```

Arguments:
- `topics.csv` — input file with a `topic` column (default: `topics.csv`)
- `output/` — directory for generated posts (default: `output`)

## CSV format

```
topic
AI automation for small business
WhatsApp chatbots for customer service
```

## Output

For each topic, the script creates one file per audience:

```
output/
  ai_automation_for_small_business__executives.txt
  ai_automation_for_small_business__developers.txt
  ai_automation_for_small_business__marketers.txt
```

## Configuration

Constants at the top of `generate_posts.py`:

- `MODEL` — Claude model to use
- `MAX_TOKENS` — response length cap
- `REQUEST_DELAY_SECONDS` — pause between requests
- `MAX_RETRIES` — retry count for failed requests
- `AUDIENCES` — list of target audiences

## Tools used

Python, Claude API (Anthropic SDK), CSV processing.
