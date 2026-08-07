import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db.session import AsyncSessionLocal
from app.db.models import Task, Label, User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_n1_preloading():
    logger.info("Executing task preloading query with selectinload...")
    async with AsyncSessionLocal() as session:
        # Preload labels and assignee cleanly to avoid N+1 queries
        stmt = (
            select(Task)
            .options(
                selectinload(Task.labels),
                selectinload(Task.assignee),
                selectinload(Task.comments),
            )
            .where(Task.deleted_at.is_(None))
        )
        result = await session.execute(stmt)
        tasks = result.scalars().all()

        logger.info(f"Retrieved {len(tasks)} tasks.")
        for task in tasks:
            label_names = [label.name for label in task.labels]
            assignee_name = task.assignee.full_name if task.assignee else "Unassigned"
            comment_count = len(task.comments)
            logger.info(
                f"Task: '{task.title}' | Status: {task.status.value} | "
                f"Assignee: {assignee_name} | Labels: {label_names} | Comments: {comment_count}"
            )


if __name__ == "__main__":
    asyncio.run(test_n1_preloading())
