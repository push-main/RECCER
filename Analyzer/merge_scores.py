from collections import defaultdict

def merge_sources(reddit_data, youtube_data, reddit_weight=0.6, youtube_weight=0.4):
    all_products = set(reddit_data.keys()) | set(youtube_data.keys())
    merged = {}

    for product in all_products:
        r = reddit_data.get(product, {})
        y = youtube_data.get(product, {})

        r_score = r.get("score", 0)
        y_score = y.get("score", 0)

        r_mentions = r.get("mentions", 0)
        y_mentions = y.get("mentions", 0)

        r_avg = r.get("avg_sentiment", 0)
        y_avg = y.get("avg_sentiment", 0)

        # Weighted final score
        final_score = round((reddit_weight * r_score) + (youtube_weight * y_score), 3)

        # Weighted average sentiment (optional)
        total_mentions = r_mentions + y_mentions
        if total_mentions > 0:
            avg_sentiment = round((r_avg * r_mentions + y_avg * y_mentions) / total_mentions, 3)
        else:
            avg_sentiment = 0

        snippets = (r.get("snippets") or []) + (y.get("snippets") or [])

        merged[product] = {
            "mentions": total_mentions,
            "avg_sentiment": avg_sentiment,
            "score": final_score,
            "snippets": snippets[:3],
        }

    # Sort by final score
    return dict(sorted(merged.items(), key=lambda x: x[1]["score"], reverse=True))
