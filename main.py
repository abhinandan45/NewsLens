from collect import collect
from filter import remove_sent, mark_sent
from summarize import build_digest
from send import send_all, send_telegram


def fallback_message(items):
    lines = ["🔍 NewsLens (Gemini fail hua, sirf headlines)\n"]
    for i in items:
        lines.append(f"• [{i['source']}] {i['title']}\n  {i['link']}")
    return ["\n".join(lines)[:4000]]


def main():
    items = collect()
    print("Collect:", len(items))

    new_items = remove_sent(items)
    print("Naye items:", len(new_items))

    if not new_items:
        send_telegram("🔍 NewsLens: aaj koi naya item nahi mila.")
        return

    parts = build_digest(new_items)
    if parts is None:
        print("Gemini fail, fallback bhej raha hoon")
        parts = fallback_message(new_items)

    if send_all(parts):
        mark_sent(new_items)
        print("Bhej diya aur sent.json update ho gaya")
    else:
        print("Bhejna fail hua, sent.json update NAHI kiya")


if __name__ == "__main__":
    main()