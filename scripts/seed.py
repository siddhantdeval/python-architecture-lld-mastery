import asyncio
import logging
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
from app.db.session import AsyncSessionLocal
from app.db.models import (
    Organization,
    OrgMembership,
    OrgRole,
    User,
    UserRole,
    Project,
    ProjectMember,
    ProjectRole,
    Task,
    TaskStatus,
    TaskPriority,
    Label,
    TaskLabel,
    Comment,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_data():
    logger.info("Starting database seed...")
    async with AsyncSessionLocal() as session:
        async with session.begin():
            # 1. Organizations (2 Orgs)
            org1 = Organization(name="Acme Corp", slug="acme-corp")
            org2 = Organization(name="Stark Industries", slug="stark-industries")
            session.add_all([org1, org2])
            await session.flush()

            # 2. Users (3 Users: admin, member, viewer)
            user_admin = User(
                email="admin@acme.com",
                hashed_password="hashed_secret_admin",
                full_name="Alice Admin",
                role=UserRole.ADMIN,
                org_id=org1.id,
            )
            user_member = User(
                email="dev@acme.com",
                hashed_password="hashed_secret_dev",
                full_name="Bob Developer",
                role=UserRole.MEMBER,
                org_id=org1.id,
            )
            user_viewer = User(
                email="viewer@stark.com",
                hashed_password="hashed_secret_viewer",
                full_name="Charlie Viewer",
                role=UserRole.VIEWER,
                org_id=org2.id,
            )
            session.add_all([user_admin, user_member, user_viewer])
            await session.flush()

            # Org Memberships
            mem1 = OrgMembership(org_id=org1.id, user_id=user_admin.id, role=OrgRole.OWNER)
            mem2 = OrgMembership(org_id=org1.id, user_id=user_member.id, role=OrgRole.MEMBER)
            mem3 = OrgMembership(org_id=org2.id, user_id=user_viewer.id, role=OrgRole.MEMBER)
            session.add_all([mem1, mem2, mem3])

            # 3. Projects (2 Projects)
            proj1 = Project(
                name="Core API Infrastructure",
                description="Backend FastAPI service with async SQLAlchemy database layer",
                key="API",
                org_id=org1.id,
            )
            proj2 = Project(
                name="Frontend Web Application",
                description="React client application with Tailwind CSS",
                key="WEB",
                org_id=org1.id,
            )
            session.add_all([proj1, proj2])
            await session.flush()

            # Project Members
            pm1 = ProjectMember(project_id=proj1.id, user_id=user_admin.id, role=ProjectRole.LEAD)
            pm2 = ProjectMember(project_id=proj1.id, user_id=user_member.id, role=ProjectRole.MEMBER)
            pm3 = ProjectMember(project_id=proj2.id, user_id=user_member.id, role=ProjectRole.MEMBER)
            session.add_all([pm1, pm2, pm3])

            # 4. Labels (3 Labels)
            label_bug = Label(name="bug", color="#EF4444", org_id=org1.id)
            label_feature = Label(name="feature", color="#3B82F6", org_id=org1.id)
            label_techdebt = Label(name="tech-debt", color="#F59E0B", org_id=org1.id)
            session.add_all([label_bug, label_feature, label_techdebt])
            await session.flush()

            # 5. Tasks (5 Tasks)
            now = datetime.utcnow()
            t1 = Task(
                title="Configure SQLAlchemy 2.0 Async Models",
                description="Define base mixins, 9 domain entities, and indexes",
                status=TaskStatus.DONE,
                priority=TaskPriority.HIGH,
                due_date=now + timedelta(days=2),
                estimated_hours=6.0,
                actual_hours=5.5,
                project_id=proj1.id,
                assignee_id=user_member.id,
                reporter_id=user_admin.id,
                org_id=org1.id,
            )
            t2 = Task(
                title="Setup Alembic Migrations",
                description="Configure async migration runner in env.py",
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.URGENT,
                due_date=now + timedelta(days=3),
                estimated_hours=4.0,
                actual_hours=2.0,
                project_id=proj1.id,
                assignee_id=user_member.id,
                reporter_id=user_admin.id,
                org_id=org1.id,
            )
            t3 = Task(
                title="Implement Authentication Endpoints",
                description="JWT access and refresh tokens with Redis blacklisting",
                status=TaskStatus.TODO,
                priority=TaskPriority.HIGH,
                due_date=now + timedelta(days=7),
                estimated_hours=8.0,
                project_id=proj1.id,
                assignee_id=user_member.id,
                reporter_id=user_admin.id,
                org_id=org1.id,
            )
            t4 = Task(
                title="Design Dashboard Layout",
                description="Create modern responsive grid layout for project tasks",
                status=TaskStatus.TODO,
                priority=TaskPriority.MEDIUM,
                due_date=now + timedelta(days=10),
                estimated_hours=12.0,
                project_id=proj2.id,
                assignee_id=user_member.id,
                reporter_id=user_admin.id,
                org_id=org1.id,
            )
            t5 = Task(
                title="Fix CORS preflight headers on WebSocket route",
                description="Resolve socket connection refusal in Safari",
                status=TaskStatus.CANCELLED,
                priority=TaskPriority.LOW,
                due_date=now - timedelta(days=1),
                estimated_hours=2.0,
                project_id=proj2.id,
                assignee_id=None,
                reporter_id=user_member.id,
                org_id=org1.id,
            )
            session.add_all([t1, t2, t3, t4, t5])
            await session.flush()

            # Task Labels
            tl1 = TaskLabel(task_id=t1.id, label_id=label_feature.id)
            tl2 = TaskLabel(task_id=t2.id, label_id=label_techdebt.id)
            tl3 = TaskLabel(task_id=t5.id, label_id=label_bug.id)
            session.add_all([tl1, tl2, tl3])

            # 6. Comments (2 Comments)
            c1 = Comment(
                body="Base mixins and all 9 entities defined cleanly with back_populates.",
                task_id=t1.id,
                author_id=user_member.id,
            )
            c2 = Comment(
                body="Initial migration revision generated and ready for testing.",
                task_id=t2.id,
                author_id=user_admin.id,
            )
            session.add_all([c1, c2])

    logger.info("Database seed completed successfully!")


if __name__ == "__main__":
    asyncio.run(seed_data())
