import os

from flask import Flask, request, render_template
from query_builder import generate_queries
from reddit_scrape import fetch_reddit_threads_threaded
from youtube_scrape import fetch_youtube_threads_threaded
from analyzer import ProductSentimentAggregator
from merge_scores import merge_sources
from stat_merger import merge_product_stats

app = Flask(__name__, template_folder="App/templates", static_folder="App/static")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/recommend", methods=["POST"])
def recommend():
    filters = {
        "category": request.form.get("category"),
        "budget": request.form.get("budget"),
        "brand": request.form.get("brand"),
        "features": [f.strip() for f in request.form.get("features", "").split(",") if f.strip()],
    }

    queries = generate_queries(filters)
    query_brand = filters.get("brand")

    print("[INFO] Queries to run:")
    for q in queries:
        print(f" > {q}")

    reddit_results = {}
    youtube_results = {}

    for query in queries:
        # --- Reddit Analysis (threaded) ---
        reddit_threads = fetch_reddit_threads_threaded([query], post_limit=3, comment_limit=3, reply_limit=2)
        reddit_analyzer = ProductSentimentAggregator(query_brand=query_brand)
        for thread in reddit_threads:
            reddit_analyzer.process_thread(thread['top_comment'])
        merge_product_stats(reddit_results, reddit_analyzer.get_ranked_products())

        # --- YouTube Analysis (threaded) ---
        youtube_threads = fetch_youtube_threads_threaded(query, video_limit=3, comment_limit=3)
        youtube_analyzer = ProductSentimentAggregator(query_brand=query_brand)
        for thread in youtube_threads:
            youtube_analyzer.process_thread(thread['top_comment'])
        merge_product_stats(youtube_results, youtube_analyzer.get_ranked_products())

    # --- Merge Reddit + YouTube ---
    merged = merge_sources(reddit_results, youtube_results)

    filtered = {k: v for k, v in merged.items() if v["score"] > 0}

    return render_template(
        "results.html",
        results=filtered,
        filters=filters,
        result_count=len(filtered),
    )


if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(debug=debug)
    