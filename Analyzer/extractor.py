from rapidfuzz import fuzz
import re

SUFFIXES = ['pro', 'plus', 'max', 'ultra', '5g', 'lite', 'prime', 'neo']

def normalize(text):
    return re.sub(r'\W+', ' ', text.lower()).strip()

def extract_brand_from_text(text, known_products):
    text_norm = normalize(text)
    for product in known_products:
        brand = normalize(product).split()[0]
        if brand in text_norm:
            return brand
    return None

def is_subset(tokens1, tokens2):
    return set(tokens1[1:]) < set(tokens2[1:])  # skip brand

def suppress_variants(matches):
    final = []
    for i, (prod_i, score_i) in enumerate(matches):
        keep = True
        brand_i = prod_i.split()[0]
        for j, (prod_j, _) in enumerate(matches):
            if i != j and prod_i in prod_j and prod_j.split()[0] == brand_i:
                keep = False
                break
        if keep:
            final.append((prod_i, score_i))
    return final

def extract_best_products(comment, known_products, query_brand=None, top_n=3):
    comment_norm = normalize(comment)
    comment_tokens = set(comment_norm.split())
    matches = []

    for product in known_products:
        product_norm = normalize(product)
        product_tokens = product_norm.split()

        brand = product_tokens[0]
        model_tokens = product_tokens[1:]

        matched_tokens = [t for t in model_tokens if t in comment_tokens]
        token_overlap_score = len(matched_tokens) / max(1, len(model_tokens))
        fuzzy_score = fuzz.partial_ratio(comment_norm, product_norm)

        common_tokens = [t for t in product_tokens if t in comment_tokens]
        if all(t.isdigit() or t in SUFFIXES for t in common_tokens):
            continue

        if fuzzy_score > 90 and len(model_tokens) > 1:
            last_tokens = model_tokens[-2:] if len(model_tokens) >= 2 else model_tokens
            if not all(t in comment_tokens for t in last_tokens):
                continue

        if query_brand and normalize(brand) != normalize(query_brand):
            if token_overlap_score < 0.6 or fuzzy_score < 95:
                continue

        if token_overlap_score >= 1.0 or fuzzy_score >= 95:
            score = token_overlap_score + fuzzy_score / 100 + 0.05 * len(model_tokens)

            matches.append((product, score, product_tokens))

    # Demote subset variants
    for i in range(len(matches)):
        for j in range(len(matches)):
            if i != j:
                p1, s1, t1 = matches[i]
                p2, s2, t2 = matches[j] 
                if t1[0] == t2[0]:  # same brand
                    if is_subset(t1, t2):
                        matches[i] = (p1, s1 * 0.6, t1)
                    elif is_subset(t2, t1):
                        matches[j] = (p2, s2 * 0.6, t2)

    matches = [(p, s) for p, s, _ in matches]
    matches.sort(key=lambda x: x[1], reverse=True)
    matches = suppress_variants(matches)

    return [m[0] for m in matches[:top_n]]
