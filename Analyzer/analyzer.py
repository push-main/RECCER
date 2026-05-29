from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import torch.nn.functional as F
from extractor import extract_best_products, extract_brand_from_text
from collections import defaultdict
import json
import math
model_name = "cardiffnlp/twitter-roberta-base-sentiment"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)
sentiment_pipeline = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)


# Load known products
with open("known_products.json") as f:
    known_products = json.load(f)

def get_transformer_sentiment(text, window_size=400, stride=200):
    if not text.strip():
        return 0.0

    label_map = {
        "LABEL_0": -1.0,   # Negative
        "LABEL_1":  0.0,   # Neutral
        "LABEL_2":  1.0    # Positive
    }

    sentiments = []
    for i in range(0, len(text), stride):
        snippet = text[i:i + window_size].strip()
        if not snippet:
            continue

        result = sentiment_pipeline(snippet)[0]
        label = result["label"]
        score = result["score"]
        mapped = label_map.get(label, 0.0)
        sentiments.append(mapped * score)

        if i + window_size >= len(text):
            break

    return round(sum(sentiments) / len(sentiments), 3) if sentiments else 0.0



def get_snippet_near_product(text, product):
    idx = text.lower().find(product.lower())
    if idx == -1:
        return text
    window = 100
    start = max(0, idx - window)
    end = min(len(text), idx + window)
    return text[start:end]

class ProductSentimentAggregator:
    def __init__(self, query_brand=None):
        self.products = defaultdict(list)
        self.query_brand = query_brand

    def get_sentiment_score(self, text):
        return get_transformer_sentiment(text)


    def analyze_text(self, text, brand=None, fallback_products=None):
        found_products = extract_best_products(text, known_products, query_brand=brand)
        targets = fallback_products if fallback_products else found_products
        if not targets:
            return
        for product in targets:
            snippet = get_snippet_near_product(text, product)
            score = self.get_sentiment_score(snippet)
            self.products[product.strip().lower()].append((snippet,score))

    def process_thread(self, top_comment):
        if not hasattr(top_comment, 'body'):
            return

        top_text = top_comment.body
        top_products = extract_best_products(top_text, known_products)

        # Step 1: Inferred brand logic
        if self.query_brand:
            inferred_brand = self.query_brand
        elif top_products:
            inferred_brand = top_products[0].split()[0]
        else:
            inferred_brand = extract_brand_from_text(top_text, known_products)

        # Step 2: Analyze top comment
        self.analyze_text(top_text, brand=inferred_brand)




    def get_ranked_products(self, num_snippets=3):
        results = {}
        for product, entries in self.products.items():
            if not entries:
                continue
            
            # entries now should be tuples: (text, score)
            scores = [score for _, score in entries]
            avg = sum(scores) / len(scores)
            mentions = len(scores)

            # 🔴 Skip low-confidence entries
            if abs(avg) < 0.2:
                continue

            # ✅ New scoring formula: score = sentiment * log(1 + mentions)
            score = round(avg * math.log(1 + mentions), 3)
            if score <= 0:
                continue

            # Grab up to num_snippets comments for presentation
            snippets = [text for text, _ in entries][:num_snippets]

            results[product] = {
                "mentions": mentions,
                "avg_sentiment": round(avg, 3),
                "score": score,
                "snippets": snippets  # new key with example comments
            }

        # Sort by score descending
        return dict(sorted(results.items(), key=lambda x: x[1]["score"], reverse=True))



