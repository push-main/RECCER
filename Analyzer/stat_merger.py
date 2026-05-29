def merge_product_stats(accum, new_data):
    for product, stats in new_data.items():
        if product not in accum:
            accum[product] = stats
        else:
            a = accum[product]
            n_mentions = a["mentions"] + stats["mentions"]
            if n_mentions == 0:
                continue
            # Weighted average sentiment
            avg_sent = (
                (a["avg_sentiment"] * a["mentions"] + stats["avg_sentiment"] * stats["mentions"]) / n_mentions
            )
            # Recalculate score
            score = round(avg_sent * n_mentions, 3)

            snippets = (a.get("snippets") or []) + (stats.get("snippets") or [])

            accum[product] = {
                "mentions": n_mentions,
                "avg_sentiment": round(avg_sent, 3),
                "score": score,
                "snippets": snippets[:3],
            }
