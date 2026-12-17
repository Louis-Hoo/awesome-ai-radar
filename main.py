import os
import requests
import json
from datetime import datetime

# AI categories and their matching keywords.
CATEGORIES = {
    "🧠 AI Agent & Multi-Agent Frameworks": ["agent", "crewai", "autogen", "langgraph", "workflow", "multi-agent", "orchestration"],
    "⚡ LLM Inference & Serving Engines": ["vllm", "ollama", "tensorrt-llm", "inference", "serving", "llm-inference", "llama.cpp"],
    "🛠️ RAG & Vector Databases": ["rag", "vector", "milvus", "qdrant", "chroma", "pinecone", "llamaindex", "embedding"],
    "🎨 LLM Fine-tuning & Training": ["lora", "fine-tune", "unsloth", "deepspeed", "training", "peft", "qlora"],
    "🔌 MCP & Tool Use Ecosystem": ["mcp", "model context protocol", "tool-use", "plugin", "function-calling"],
    "🌐 Vision, Audio & Multimodal AI": ["whisper", "multimodal", "vision", "audio", "speech", "diffusion", "image-generation"],
    "🧑‍💻 AI-powered Coding Assistants": ["claude code", "aider", "coding-assistant", "copilot", "code-generation", "llm-coder"],
    "📊 Prompt Engineering & Evaluation": ["prompt", "evaluation", "eval", "benchmark", "prompt-engineering"],
    "🛡️ AI Safety, Security & Guardrails": ["guardrail", "safety", "security", "jailbreak", "red-teaming", "moderation"],
    "🏠 Self-Hosted Open Source AI Apps": ["dify", "open-webui", "chatgpt-ui", "self-hosted", "knowledge-base", "ai-app"]
}

def fetch_trending_ai_repos():
    url = "https://api.github.com/search/repositories"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Awesome-AI-Radar-Bot"
    }
    
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
        
    repositories = {}
    for topic in ("ai", "llm", "machine-learning"):
        params = {
            "q": f"topic:{topic} stars:>100",
            "sort": "stars",
            "order": "desc",
            "per_page": 100,
        }
        try:
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            results = response.json()
        except requests.RequestException as error:
            raise RuntimeError(f"GitHub search failed for topic {topic}: {error}") from error
        if results["incomplete_results"]:
            raise RuntimeError(f"GitHub returned incomplete search results for topic {topic}")
        for repo in results["items"]:
            repositories[repo["id"]] = repo

    return sorted(repositories.values(), key=lambda repo: repo["stargazers_count"], reverse=True)[:100]

def classify_repo(repo):
    text = (repo.get("name", "") + " " + 
            str(repo.get("description", "")) + " " + 
            " ".join(repo.get("topics", []))).lower()
    
    scores = {}
    for cat, keywords in CATEGORIES.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scores[cat] = score
            
    if scores:
        return max(scores, key=scores.get)
    return "🏠 Self-Hosted Open Source AI Apps"

def calculate_score(repo):
    stars = repo.get("stargazers_count", 0)
    forks = repo.get("forks_count", 0)
    return stars + (forks * 2)

def generate_markdown(categorized_data):
    today = datetime.now().strftime("%Y-%m-%d")
    anchors = {
        cat: cat.split(" ", 1)[1].lower().replace(" & ", "-").replace(" ", "-").replace(",", "")
        for cat in CATEGORIES
    }
    md = f"""# 🚀 Awesome AI Agent & LLM Radar

> **🔥 A daily ranking of open-source AI agent and LLM projects on GitHub**
>
> Discover notable projects across 10 categories without sifting through search results.
>
> 📅 **Last updated:** `{today}`
>
> 🌟 If you find this radar useful, give it a **star**.

---

## 📑 Quick Navigation (10 Categories)
"""
    for cat, anchor in anchors.items():
        md += f"- [{cat}](#{anchor})\n"
        
    md += "\n---\n"
    
    for cat, repos in categorized_data.items():
        # Use an explicit anchor so the navigation does not depend on emoji slug rules.
        md += f'\n<a name="{anchors[cat]}"></a>\n\n## {cat}\n\n'
        md += "| Rank | Project | ⭐ Stars | 🔄 Forks | 💡 Description |\n"
        md += "| :---: | :--- | :---: | :---: | :--- |\n"
        
        sorted_repos = sorted(repos, key=lambda x: x['score'], reverse=True)[:5]
        
        for idx, item in enumerate(sorted_repos, 1):
            r = item['repo']
            full_name = r['full_name']
            url = r['html_url']
            stars = r['stargazers_count']
            forks = r['forks_count']
            desc = (r['description'] or "No description available").replace("|", "-").strip()
            if len(desc) > 80:
                desc = desc[:78] + "..."
                
            md += f"| **#{idx}** | [{full_name}]({url}) | ⭐ {stars} | 🔄 {forks} | {desc} |\n"
            
        if not sorted_repos:
            md += "| - | No projects listed yet | - | - | - |\n"
            
    md += """
---

## 💎 Sponsors & Partners
> Want to feature your AI product, API, or open-source project? Get in touch about a featured placement.

- **🔥 Featured spot #1:** Available for an AI product or SaaS service.
- **⚡ Featured spot #2:** Available for a developer tool or compute platform.

---

## ☕ Sponsor & Support
If these rankings save you time, consider buying us a coffee or starring the repository.
- 💖 **GitHub Sponsors**: [Sponsor this project](https://github.com/)
- ☕ **Buy Me a Coffee**: [Support the author](https://buymeacoffee.com/)

---
*Powered by Python & GitHub Actions 🤖 | Auto-updated daily.*
"""
    return md

def main():
    print("🚀 Fetching popular AI projects from GitHub...")
    repos = fetch_trending_ai_repos()
    print(f"📦 Fetched {len(repos)} candidate projects.")
    
    categorized = {cat: [] for cat in CATEGORIES.keys()}
    
    for repo in repos:
        cat = classify_repo(repo)
        score = calculate_score(repo)
        categorized[cat].append({
            "repo": repo,
            "score": score
        })
        
    markdown_content = generate_markdown(categorized)
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(markdown_content)
        
    print("✅ Generated the rankings in README.md.")

if __name__ == "__main__":
    main()