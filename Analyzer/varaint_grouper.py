

from collections import defaultdict

SUFFIXES_TO_GROUP = [" pro", " plus", " max", " ultra", " 5g"]

def simplify_variant_name(name):
   
    name = name.lower().strip()
    for suffix in SUFFIXES_TO_GROUP:
        if name.endswith(suffix):
            name = name.replace(suffix, "").strip()
    return name

def group_by_model_family(product_scores: dict) -> dict:

    
    grouped = defaultdict(lambda: {"variants": {}})

    for full_name, data in product_scores.items():
        group_key = simplify_variant_name(full_name)
        grouped[group_key]["variants"][full_name] = data

    return grouped
