import argparse
import json

FIELDS = ("id", "name", "category", "price", "image", "description", "includes")


def load(path):
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    return {row["id"]: {field: row.get(field) for field in FIELDS} for row in data}


def diff(before, after):
    changes = []
    for slug in sorted(set(before) | set(after)):
        if slug not in before:
            changes.append({"id": slug, "change": "added", "after": after[slug]})
        elif slug not in after:
            changes.append({"id": slug, "change": "removed", "before": before[slug]})
        else:
            fields = {field: (before[slug][field], after[slug][field]) for field in FIELDS if before[slug][field] != after[slug][field]}
            if fields:
                changes.append({"id": slug, "change": "changed", "fields": fields})
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args()
    result = diff(load(args.before), load(args.after))
    print(json.dumps(result, indent=2, ensure_ascii=False))
