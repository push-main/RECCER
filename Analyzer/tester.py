# test_extraction.py

from extractor import extract_best_products
import json

# Load known products
with open("known_products.json") as f:
    known_products = json.load(f)

# Sample comments to test
comments = [
    "The Realme GT Neo 3 is a beast for gaming!",
    "I love my Samsung Galaxy M14, great battery life.",
    "Avoid the Poco X4 Pro, terrible display quality.",
    "Which is better: OnePlus 9 or Realme GT?",
    "Just bought the iPhone 12 Pro Max – amazing phone!",
    "Any opinions on the Moto Edge 40?",
    "Pixel 7 is my daily driver, love the clean Android experience.",
    "Nord CE 2 or Redmi Note 12 Pro for under 25k?"
]

# Optional: Set a query brand
query_brand = None  # Example: "realme"

for i, comment in enumerate(comments, 1):
    products = extract_best_products(comment, known_products, query_brand=query_brand)
    print(f"{i}. Comment: {comment}")
    print(f"   Extracted Products: {products}")
