import asyncio
import sys

from shtory_agents.app_state import AppContext
from shtory_agents.articles.plan import load_plan, save_plan
from shtory_agents.content.angles import angle_blocked
from shtory_agents.db.session import make_session_factory
from shtory_agents.kb.facts import get_facts
from shtory_agents.settings import get_settings
from shtory_agents.util import utcnow
from datetime import datetime
from zoneinfo import ZoneInfo


async def main() -> None:
    settings = get_settings()
    app = AppContext(
        settings=settings,
        facts=get_facts(),
        session_factory=make_session_factory(settings),
    )
    plan = await load_plan(app)
    async with app.repo() as repo:
        history = await repo.recent_angles(90)
    now = datetime.now(ZoneInfo(settings.tz))
    future = [
        item
        for item in plan.get("items") or []
        if item.get("status") == "planned"
        and str(item.get("due") or "")[:10] > "2026-12-05"
    ]
    future.sort(
        key=lambda item: (str(item.get("due") or ""), int(item.get("slot") or 0))
    )
    safe = [item for item in future if not angle_blocked(history, item, now)]
    chosen = (safe or future)[:2]
    if len(chosen) < 2:
        print("not enough future topics", len(chosen))
        return
    for slot, item in zip((1, 2), chosen):
        print("move", item.get("due"), item.get("title"), "->", "2026-12-04", slot)
        item["due"] = "2026-12-04"
        item["slot"] = slot
        item["status"] = "planned"
        item["attempts"] = 0
        item["next_try"] = ""
        item["error"] = ""
        item["updated_at"] = utcnow().isoformat()
    plan["updated_at"] = utcnow().isoformat()
    await save_plan(app, plan)
    print("saved")


asyncio.run(main())
