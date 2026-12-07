# Universal Web QA Bot

An interactive AI application that lets users ask questions about the content of a webpage. Enter a website URL and a question, and the app retrieves readable page content and uses an LLM to generate a response based on that content.

**Live Demo:** https://huggingface.co/spaces/duaajaved321/MSDSF24M005_ver1

## Project Overview

The goal of this project is to make information on webpages easier to explore. Instead of manually reading an entire page, a user can provide its URL and ask a question about the information available on it.

The application uses ZenRows to retrieve webpage content, BeautifulSoup to clean the HTML, and Groq's Llama model to generate an answer through a simple Gradio interface.

## Key Features

- Accepts a webpage URL and a natural-language question.
- Retrieves JavaScript-rendered webpage content using the ZenRows API.
- Removes common non-content HTML elements such as scripts, styles, navigation, headers, and footers.
- Sends the extracted text and the user's question to an LLM.
- Displays the generated response in an interactive Gradio interface.
- Includes basic URL and webpage retrieval error handling.

## How It Works

```mermaid
flowchart TD
    A[User enters webpage URL] --> B[User asks a question]
    B --> C[Gradio interface]
    C --> D[ZenRows API retrieves webpage]
    D --> E[BeautifulSoup parses HTML]
    E --> F[Remove scripts, styles, navigation and other unwanted elements]
    F --> G[Extract and limit text to 10,000 characters]
    G --> H[Build prompt with webpage content]
    H --> I[Groq API - Llama 3.3 70B]
    I --> J[Generate answer]
    J --> K[Display answer in Gradio]
```

## Technical Workflow

| Step | Component | What it does |
|---|---|---|
| 1. User input | Gradio | Collects a webpage URL and question |
| 2. Webpage retrieval | ZenRows API | Retrieves webpage HTML, with JavaScript rendering enabled |
| 3. HTML parsing | BeautifulSoup | Parses the returned HTML |
| 4. Text extraction | Python | Removes selected non-content elements and extracts readable text |
| 5. Context preparation | Python | Limits extracted content to 10,000 characters |
| 6. Answer generation | Groq API + Llama 3.3 70B Versatile | Generates an answer using the webpage text and question |
| 7. Output | Gradio | Shows the answer to the user |

## Technology Stack

- **Python** — application logic and integration
- **Gradio** — interactive user interface
- **ZenRows API** — webpage retrieval and JavaScript rendering
- **BeautifulSoup4** — HTML parsing and text extraction
- **Requests** — HTTP requests to ZenRows
- **Groq API** — access to the language model
- **Llama 3.3 70B Versatile** — answer generation

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/duaajaved321/Universal-Web-QA-Bot.git
cd Universal-Web-QA-Bot
```

### 2. Install dependencies

```bash
pip install gradio groq requests beautifulsoup4
```

### 3. Set API keys

The application expects two environment variables:

- `ZENROWS_KEY` — your ZenRows API key
- `GROQ_KEY` — your Groq API key

On Windows PowerShell:

```powershell
$env:ZENROWS_KEY="your_zenrows_api_key"
$env:GROQ_KEY="your_groq_api_key"
```

On macOS or Linux:

```bash
export ZENROWS_KEY="your_zenrows_api_key"
export GROQ_KEY="your_groq_api_key"
```

Keep API keys private. Do not commit them to GitHub.

### 4. Start the application

```bash
python "app (1).py"
```

Gradio will provide a local URL in the terminal. Open it in your browser to use the application.

## Example Use Case

1. Enter the URL of an article or informational webpage.
2. Ask a question about its content, such as: "What are the main points discussed on this page?"
3. Select **Analyze Website**.
4. Read the answer displayed by the application.

The answer depends on the text successfully retrieved from the webpage.

## Current Scope and Limitations

This project is a **context-based webpage question-answering prototype**. The extracted webpage text is passed directly to the language model as context.

It does not currently use document embeddings, a vector database, semantic search, or a multi-chunk retrieval pipeline. The application also limits the extracted page text to 10,000 characters, so information beyond that limit may not be considered.

The prompt asks the model to use the supplied webpage content, but this does not guarantee that every answer is accurate. Always verify important information against the original webpage.

## Possible Improvements

- Add stronger URL validation and safeguards for requests to arbitrary websites.
- Improve handling of empty pages, blocked requests, and API errors.
- Use structured content extraction and chunking instead of a fixed character limit.
- Add source snippets or links to help users verify answers.
- Introduce semantic retrieval for longer webpages.
- Add a `requirements.txt` file and automated tests.
- Evaluate answer quality using a prepared set of questions and reference answers.

## What This Project Demonstrates

- Integrating third-party APIs in a Python application.
- Retrieving and processing webpage content.
- Extracting useful text from HTML.
- Connecting an LLM to user-provided context.
- Building an interactive application with Gradio.
- Managing API credentials through environment variables.

---

**Note:** This project is an educational prototype. Please verify generated answers using the original webpage.
