# Weekly IG Post Generator (Rumah123)

Automated pipeline that fetches recent Indonesian property news headlines/summaries and generates a weekly Instagram post draft tailored to Rumah123's audience.

## How It Works
1. Fetches recent property items from configured RSS feeds (`fetch_latest_news`), with a local fallback dataset (`FALLBACK_NEWS`) if network/RSS access is unavailable.
2. Builds a structured prompt (`build_user_prompt`) combining the news items with content rules (hook, key takeaway, Rumah123 CTA, comment question, hashtags).
3. Calls `gemini-2.5-flash` with `SYSTEM_PROMPT` when `GEMINI_API_KEY` is provided, or falls back to a deterministic template if no API key is set.

## Setup & Run
```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"
python generator.py
