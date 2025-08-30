# query_builder.py

def generate_queries(filters):
    category = filters.get("category", "product")
    budget = filters.get("budget")
    use_case = filters.get("use_case")
    brand = filters.get("brand")
    features = filters.get("features", [])

    # Budget phrasing: 30000 → ["30000", "30k"]
    budget_phrases = []
    if budget:
        budget = int(budget)
        budget_phrases = [str(budget), f"{budget // 1000}k"]

    queries = []

    # Base query templates
    base_templates = [
        "best {category}s under {price}",
        "top {category}s under {price}",
        "which {category} to buy under {price}"
    ]

    use_case_templates = [
        "best {category}s under {price} for {use_case}",
        "top {category}s under {price} for {use_case}",
        "which {category} to buy under {price} for {use_case}"
    ]

    feature_templates = [
        "best {category}s under {price} with good {feature}",
        "top {category}s under {price} with best {feature}"
    ]

    # Generate queries
    for price in budget_phrases or [None]:
        for tmpl in base_templates:
            if price:
                queries.append(tmpl.format(category=category, price=price))

        if use_case and price:
            for tmpl in use_case_templates:
                queries.append(tmpl.format(category=category, price=price, use_case=use_case))

        if features and price:
            for feature in features:
                for tmpl in feature_templates:
                    queries.append(tmpl.format(category=category, price=price, feature=feature))

        if brand and price:
            queries.append(f"best {brand} {category}s under {price}")

    return queries
