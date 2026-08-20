# QuickQuery // Minimalist Info Retrieval System

QuickQuery is a highly premium, modern, and strictly monochrome (black and white) web application that serves as an interface for querying and reading information from two popular educational sources: **Wikipedia** and **Encyclopædia Britannica**.

The application uses an asynchronous Python backend to query both sources in parallel and serves an elegant, minimalist single-page frontend.

---

## Features

- **Strictly Monochrome Aesthetic**: Styled with a clean, high-contrast, editorial design using premium serif (*Playfair Display*) and sans-serif (*Inter*) typography.
- **Dynamic Light/Dark Themes**: Toggle between **Light Monochrome** (white background, black text/borders) and **Dark Monochrome** (black background, white text/borders) with a single click.
- **Parallel Integration**: Queries Wikipedia's API and scrapes Britannica search results simultaneously using Python's concurrent execution to ensure lightning-fast responses.
- **Inline Article Reader**: Click on any Britannica search result to dynamically fetch, render, and read its full contents within the same window without navigating away.
- **Resilient Fallback Mode**: Automatically falls back to offline educational demo data for common searches (e.g., "Machine Learning", "Albert Einstein") if network requests are blocked.

---

## Project Structure

```text
script_mini_app/
│
├── server.py              # Starlette application serving index.html and backend APIs
├── index.html             # Single-page frontend with responsive layouts, CSS, and logic
├── sources.py             # Combined module for Wikipedia and Britannica query integration
├── requirements.txt       # Dependencies (Streamlit, Starlette, Uvicorn, BS4, requests)
└── .venv/                 # Python virtual environment
```

---

## Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.10+ installed on your system.

### 2. Install Dependencies
Activate the virtual environment and install the required packages:

On Windows:
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux:
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Running the Web Application

To run the QuickQuery application locally, execute `server.py`:

```bash
.venv\Scripts\python.exe server.py
```

The web server will start on:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

Open this URL in your web browser to access the interface.

---

## Technical Details

### Combined Sources (`sources.py`)
Combines Wikipedia and Encyclopædia Britannica integrations into a single, clean module:
- **Wikipedia**: Utilizes Wikipedia's official MediaWiki Action API directly via the `requests` library to fetch plain text article introductions and summaries.
- **Britannica**: Since Britannica does not provide a free public API, it web-scrapes search results pages and article contents using BeautifulSoup and lxml.

### Web Server Backend (`server.py`)
Developed with **Starlette** and hosted on **Uvicorn**. To prevent the application from blocking during network requests, it delegates synchronous scraping/API requests to a Python `ThreadPoolExecutor` and runs them concurrently using `asyncio.gather`.

### Web App Frontend (`index.html`)
A single-page HTML5/CSS3 application with zero external framework dependencies. It handles theme storage in `localStorage`, updates the UI asynchronously using `fetch()`, and displays animated skeleton loaders while queries are resolving.
