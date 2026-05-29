# Recc

Social sentiment–based product recommendations from **Reddit** and **YouTube** comments. Pick a category, budget, and optional filters; Recc searches discussions, scores products with a transformer sentiment model, and ranks what people actually talk about.

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.x-black.svg)

## How it works

```
User filters → search queries → Reddit + YouTube scrape
    → product mention extraction → RoBERTa sentiment
    → merge & rank → results page
```

- **Query builder** — turns category, budget, brand, and features into search phrases.
- **Scrapers** — top posts/videos and highly voted comments.
- **Analyzer** — matches text against `known_products.json`, scores sentiment near each product name.
- **Merge** — weighted blend of Reddit (60%) and YouTube (40%) scores.

## Setup

1. **Clone and enter the project**

   ```bash
   git clone https://github.com/YOUR_USERNAME/recc.git
   cd recc/Analyzer
   ```

2. **Create a virtual environment** (recommended)

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   First run downloads the [cardiffnlp/twitter-roberta-base-sentiment](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment) model (~500MB).

4. **Configure API keys**

   ```bash
   copy .env.example .env   # Windows
   cp .env.example .env     # macOS / Linux
   ```

   Fill in:

   | Variable | Source |
   |----------|--------|
   | `REDDIT_*` | [Reddit app preferences](https://www.reddit.com/prefs/apps) (script-type app) |
   | `YOUTUBE_API_KEY` | [Google Cloud Console](https://console.cloud.google.com/) — enable YouTube Data API v3 |

   Never commit `.env`.

5. **Run the app**

   ```bash
   python app.py
   ```

   Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Project layout

```
Analyzer/
├── app.py              # Flask routes
├── analyzer.py         # Sentiment + product aggregation
├── extractor.py        # Product name matching
├── query_builder.py    # Search query generation
├── reddit_scrape.py    # Reddit threads
├── youtube_scrape.py   # YouTube comments
├── merge_scores.py     # Cross-source merge
├── known_products.json # Product catalog (extend as needed)
└── App/templates/      # HTML UI
```

## Limitations

- Recommendations are limited to products listed in `known_products.json` (phones-focused catalog).
- Depends on Reddit and YouTube API quotas; analysis can take 30–60+ seconds per search.
- Sentiment reflects comment tone, not verified purchase experience or live pricing.

## License

MIT (or adjust to your preference).
