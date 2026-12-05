import asyncio

from shtory_agents.articles.release import release_article
from shtory_agents.articles.store import load_articles
from shtory_agents.settings import get_settings

SLUGS = {
    "vertikalnye-zhalyuzi-v-gostinuyu-zamer",
    "kabel-v-kvartire-oshibki",
}


async def main() -> None:
    settings = get_settings()
    articles = load_articles()
    targets = []
    for article in articles:
        if article.get("slug") in SLUGS:
            article["date"] = "2026-12-04"
            targets.append(article)
            print("dated", article["slug"], article["date"])
    for article in targets:
        result = await release_article(settings, article)
        print(article["slug"], result.ok, result.url, result.error)


asyncio.run(main())
