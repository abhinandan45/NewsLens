import json
import os

FILE = "sent.json"


def load_sent():
    if not os.path.exists(FILE):
        return set()
    with open(FILE, "r", encoding="utf-8") as f:
        return set(json.load(f))


def save_sent(links):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(links), f, indent=2)


def remove_sent(items):
    sent = load_sent()
    return [i for i in items if i["link"] not in sent]


def mark_sent(items):
    sent = load_sent()
    sent.update(i["link"] for i in items)
    save_sent(sent)


if __name__ == "__main__":
    from collect import collect

    items = collect()
    print("Collect:", len(items))

    new_items = remove_sent(items)
    print("Naye items:", len(new_items))

    mark_sent(new_items)
    print("Save ho gaye")