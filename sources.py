BASE = "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/"

DAILY_SOURCES = {
    "Hugging Face Blog": "https://huggingface.co/blog/feed.xml",
    "Simon Willison": "https://simonwillison.net/atom/everything/",
    "Google DeepMind": "https://deepmind.google/blog/rss.xml",
    "OpenAI News": "https://openai.com/news/rss.xml",
    "Anthropic News": BASE + "feed_anthropic_news.xml",
    "Hacker News (LLM)": "https://hnrss.org/newest?q=LLM&points=50",
    "Hacker News (agents)": "https://hnrss.org/newest?q=AI+agents&points=50",
}

WEEKLY_SOURCES = {
    "vLLM": "https://github.com/vllm-project/vllm/releases.atom",
    "LangGraph": "https://github.com/langchain-ai/langgraph/releases.atom",
    "Transformers": "https://github.com/huggingface/transformers/releases.atom",
    "PyTorch Blog": "https://pytorch.org/feed.xml",
    "The Batch": BASE + "feed_the_batch.xml",
}