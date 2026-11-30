import os
import re
import time
from datetime import datetime

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL")

CONCEPTS = [
    "KV cache", "Attention mechanism", "Embeddings", "Chunking in RAG",
    "Vector database", "LoRA fine-tuning", "Quantization", "Tokenization",
    "Temperature and top-p", "Tool calling", "RAG vs fine-tuning",
    "Reranking in RAG", "Context window", "Hallucination",
    "ReAct agent loop", "LLM evaluation",
]

NEWS_RULES = """
You are NewsLens, a daily AI news assistant for a student learning AI/ML and GenAI.

STRICT RULES:
- Use ONLY the items given below for facts. Never add facts, numbers or links of your own.
- Every item must include its exact link from the list.
- Only include items useful for an AI/ML/GenAI learner. Skip general programming
  tools, funding, politics, drama and anything unrelated to AI.
- Maximum 4 items per section. If a section has no relevant item, write: Nothing important today.
- Priority tag per item: 🔴 must read, 🟡 good to know, 🟢 optional.
- Section guide: NEW MODELS = new model releases only. TOOLS & RAG = libraries, frameworks,
  security of tools, RAG techniques. RESEARCH = papers and new techniques.
  AGENTS = agents, coding agents, multi-agent systems.
- Plain text only. No markdown, no ** and no # symbols.

OUTPUT FORMAT (follow exactly):

⭐ TOP STORY
(one line: the single most important item today)

━━━━━━━━━━━━━━━
🤖 NEW MODELS
━━━━━━━━━━━━━━━
1. 🔴 Short title
What happened: (1-2 lines, only from the item)
Why it matters: (1 line, for a learner)
Learn: (2 lines explaining the general concept behind it in simple words.
This may use general knowledge but must NOT make new claims about this specific release.)
Try this: (1 small action)
Link: (exact link)

━━━━━━━━━━━━━━━
🛠 TOOLS & RAG
━━━━━━━━━━━━━━━
(same item format)

━━━━━━━━━━━━━━━
📄 RESEARCH
━━━━━━━━━━━━━━━
(same item format)

━━━━━━━━━━━━━━━
🤝 AGENTS
━━━━━━━━━━━━━━━
(same item format)

Number items 1, 2, 3 inside each section. Do not write anything before TOP STORY or after the last section.
"""

CONCEPT_RULES = """
Explain the AI/ML concept below to a beginner student in simple English.
Plain text only, no markdown symbols. Use exactly this format:
PROBLEM: (1-2 lines)
IDEA: (3-4 lines)
EXAMPLE: (1 simple example)
SELF-CHECK: (1 question the student can answer)
INTERVIEW QUESTION: (1 question an interviewer may ask about this)
Keep it under 180 words.
"""


def call_gemini(prompt):
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=MODEL, contents=prompt)
            return response.text.strip()
        except Exception as e:
            print("Fail hua, dobara try:", e)
            time.sleep(10)
    return None


def build_news_prompt(items):
    lines = []
    for n, i in enumerate(items, 1):
        lines.append(
            f"{n}. [{i['source']}] {i['title']}\n   {i['summary']}\n   LINK: {i['link']}"
        )
    return NEWS_RULES + "\n\nITEMS:\n" + "\n\n".join(lines)


def check_links(text, items):
    allowed = {i["link"] for i in items}
    found = re.findall(r"https?://[^\s)]+", text)
    fake = [u for u in found if u.rstrip(".,") not in allowed]
    if fake:
        print("⚠️ Ye links collect mein nahi the (fake ho sakte hain):", fake)
    return fake


def concept_of_the_day():
    topic = CONCEPTS[datetime.now().timetuple().tm_yday % len(CONCEPTS)]
    text = call_gemini(CONCEPT_RULES + "\nCONCEPT: " + topic)
    return topic, text


def split_message(text, limit=4000):
    parts, current = [], ""
    for block in text.split("\n\n"):
        if len(current) + len(block) + 2 > limit and current:
            parts.append(current.strip())
            current = ""
        current += block + "\n\n"
    if current.strip():
        parts.append(current.strip())
    return parts


def pack_blocks(blocks, limit=4000):
    messages, current = [], ""
    for block in blocks:
        if len(block) > limit:
            if current:
                messages.append(current.strip())
                current = ""
            messages.extend(split_message(block, limit))
            continue
        if len(current) + len(block) + 2 > limit and current:
            messages.append(current.strip())
            current = ""
        current += block + "\n\n"
    if current.strip():
        messages.append(current.strip())
    return messages


def build_digest(items):
    news = call_gemini(build_news_prompt(items))
    if news is None:
        return None
    check_links(news, items)

    topic, concept = concept_of_the_day()

    concept_block = ""
    if concept:
        concept_block = (
            "━━━━━━━━━━━━━━━\n"
            f"📚 CONCEPT OF THE DAY: {topic}\n"
            "━━━━━━━━━━━━━━━\n"
            f"{concept}"
        )

    task_block = (
        "━━━━━━━━━━━━━━━\n"
        "✅ TODAY'S TASK (20 min)\n"
        "Pick ONE 'Try this' above and do it.\n"
        "Then write 3 lines on what you learned."
    )

    all_text = news + concept_block + task_block
    minutes = max(1, round(len(all_text.split()) / 200))
    today = datetime.now().strftime("%d %b %Y")
    header = (
        f"🔍 NewsLens | {today}\n"
        f"⏱ ~{minutes} min read\n"
        "🔴 must read  🟡 good to know  🟢 optional\n\n"
    )

    blocks = [header + news]
    if concept_block:
        blocks.append(concept_block)
    blocks.append(task_block)
    return pack_blocks(blocks)


if __name__ == "__main__":
    from collect import collect

    items = collect()
    print("Items:", len(items))
    for i in items:
        print(" -", i["source"], "|", i["title"][:70])

    parts = build_digest(items)
    if parts is None:
        print("Gemini fail hua")
    else:
        for n, p in enumerate(parts, 1):
            print(f"\n===== MESSAGE {n} | {len(p)} chars =====\n")
            print(p)

