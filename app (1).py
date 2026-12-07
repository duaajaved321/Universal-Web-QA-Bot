import os
import sqlite3
from datetime import datetime, timedelta, timezone

import requests
from bs4 import BeautifulSoup
from groq import Groq
import gradio as gr

# API keys are read from environment variables / Hugging Face Secrets.
ZENROWS_KEY = os.environ.get("ZENROWS_KEY")
GROQ_KEY = os.environ.get("GROQ_KEY")

# SQLite stores extracted webpage text so the same URL does not need to
# be fetched again for every question. Cached pages are reused for 24 hours.
CACHE_DB_PATH = os.environ.get("CACHE_DB_PATH", "webpage_cache.db")
CACHE_TTL_HOURS = 24

client = Groq(api_key=GROQ_KEY)


def initialize_cache():
    """Create the webpage cache table if it does not already exist."""
    with sqlite3.connect(CACHE_DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS webpage_cache (
                url TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
            """
        )


def get_cached_page(url):
    """Return cached webpage text if it is less than 24 hours old."""
    with sqlite3.connect(CACHE_DB_PATH) as connection:
        row = connection.execute(
            "SELECT content, fetched_at FROM webpage_cache WHERE url = ?",
            (url,),
        ).fetchone()

        if row is None:
            return None

        content, fetched_at = row
        try:
            cache_time = datetime.fromisoformat(fetched_at)
            if datetime.now(timezone.utc) - cache_time < timedelta(hours=CACHE_TTL_HOURS):
                return content
        except (TypeError, ValueError):
            pass

        # Remove expired or invalid cache entries before fetching again.
        connection.execute("DELETE FROM webpage_cache WHERE url = ?", (url,))
        return None


def save_cached_page(url, content):
    """Save extracted webpage text and its retrieval time in SQLite."""
    fetched_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(CACHE_DB_PATH) as connection:
        connection.execute(
            """
            INSERT OR REPLACE INTO webpage_cache (url, content, fetched_at)
            VALUES (?, ?, ?)
            """,
            (url, content, fetched_at),
        )


def dynamic_scraper(url):
    # Check local storage first to avoid an unnecessary ZenRows request.
    cached_content = get_cached_page(url)
    if cached_content:
        return cached_content

    params = {
        "apikey": ZENROWS_KEY,
        "url": url,
        "js_render": "true",
        "premium_proxy": "true",
    }

    try:
        response = requests.get(
            "https://api.zenrows.com/v1/",
            params=params,
            timeout=30,
        )
        if response.status_code != 200:
            return f"Error: Status code {response.status_code}"

        soup = BeautifulSoup(response.text, "html.parser")
        for junk in soup(["script", "style", "nav", "footer", "header"]):
            junk.decompose()

        page_text = soup.get_text(separator=" ")
        clean_lines = [
            line.strip() for line in page_text.splitlines() if line.strip()
        ]
        extracted_text = " ".join(clean_lines)[:10000]

        if not extracted_text:
            return "Error: No readable webpage content was found."

        # Store successful extraction for reuse on later questions.
        save_cached_page(url, extracted_text)
        return extracted_text

    except requests.RequestException as error:
        return f"Failed to connect: {str(error)}"


def ask_about_url(url, question):
    if not url or not url.startswith(("http://", "https://")):
        return "❌ Please enter a valid URL (https://...)"

    if not question or not question.strip():
        return "❌ Please enter a question about the webpage."

    context = dynamic_scraper(url.strip())
    if context.startswith(("Error:", "Failed to connect:")):
        return context

    system_prompt = (
        "You are a professional Web Analyst. Use ONLY the following content:\n\n"
        f"{context}"
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
        )
        return completion.choices[0].message.content
    except Exception as error:
        return f"Unable to generate an answer: {str(error)}"


# Prepare the local cache when the application starts.
initialize_cache()

with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🌐 Universal Web QA Bot (V1)")
    with gr.Row():
        url_box = gr.Textbox(label="Target URL")
        q_box = gr.Textbox(label="Your Question")
    output_box = gr.Textbox(label="AI Analysis", lines=10)
    submit_btn = gr.Button("Analyze Website", variant="primary")
    submit_btn.click(
        fn=ask_about_url,
        inputs=[url_box, q_box],
        outputs=output_box,
    )

demo.launch()
