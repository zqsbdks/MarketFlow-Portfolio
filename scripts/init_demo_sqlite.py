"""为单容器在线演示环境初始化预填充的 SQLite 日语多门店模拟数据库。

本脚本仅供 Portfolio 云端免费演示镜像（Dockerfile.demo）构建时使用，
不影响生产环境的 MySQL 8.4 + Alembic 迁移流程。
"""

# ruff: noqa: E402

from __future__ import annotations

import asyncio
import os
import sys
from io import TextIOWrapper
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if isinstance(sys.stdout, TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8")

from sqlalchemy import BigInteger, DefaultClause, Integer, MetaData, select, text

from app.core.database import async_engine, async_session_factory
from app.core.security import hash_password
from app.crud.employees import create_employee
from app.models import Base
from app.models.employee import Employee
from app.models.enums import EmployeeRole
from app.models.store import Store

DEMO_PASSWORD = os.environ.get("APP_INITIAL_MANAGER_PASSWORD", "MarketFlow2026!")


async def create_sqlite_schema() -> None:
    """将 ORM 元数据以 SQLite 兼容方式建表（不修改原 MySQL 元数据）。"""

    metadata = MetaData()
    for table in Base.metadata.sorted_tables:
        table.to_metadata(metadata)
    for table in metadata.tables.values():
        for column in table.columns:
            if isinstance(column.type, BigInteger):
                column.type = Integer()
            if column.server_default is not None and "ON UPDATE" in str(column.server_default.arg):
                column.server_default = DefaultClause(text("CURRENT_TIMESTAMP"))
    async with async_engine.begin() as conn:
        await conn.run_sync(metadata.create_all)


async def ensure_manager_and_seed() -> None:
    """创建初始店长并灌入 1 号店 + 多门店演示数据，将演示账号设为免改密直接登录。"""

    await create_sqlite_schema()

    async with async_session_factory() as db:
        manager = await db.scalar(
            select(Employee).where(Employee.role == EmployeeRole.STORE_MANAGER).limit(1)
        )
        if manager is None:
            store = await db.scalar(select(Store).order_by(Store.id))
            if store is None:
                store = Store(
                    store_no="DP0001",
                    name="MarketFlow 高円寺店",
                    address="東京都杉並区高円寺南4-27-12",
                    phone="03-9000-0001",
                    timezone="Asia/Tokyo",
                    is_active=True,
                )
                db.add(store)
                await db.flush()
            manager = await create_employee(
                name="高橋 店長",
                role=EmployeeRole.STORE_MANAGER,
                department_id=None,
                password_hash=hash_password(DEMO_PASSWORD),
                db=db,
                store_id=store.id,
            )
            manager.must_change_password = False
            await db.commit()
            print(f"DEMO_MANAGER_READY: {manager.employee_no}")

    # 1) 灌入 1 号店 60 天完整日语超市数据
    from scripts.seed_japanese_demo import seed_japanese_demo_data

    await seed_japanese_demo_data()

    # 2) 追加 29 家门店 + 本部管理者账号（E00010）
    from scripts.seed_multi_store import seed as seed_multi_store

    await seed_multi_store()

    # 3) 灌入日语联络事项演示数据
    from scripts.seed_contact_notices import seed as seed_contact_notices

    await seed_contact_notices()

    # 4) 统一设置 E00001 店长与总部管理员密码为演示通用密码并关闭首次强制改密
    demo_hash = hash_password(DEMO_PASSWORD)
    async with async_session_factory() as db:
        targets = (
            await db.scalars(
                select(Employee).where(
                    Employee.role.in_([EmployeeRole.STORE_MANAGER, EmployeeRole.HEADQUARTERS])
                )
            )
        ).all()
        for emp in targets:
            if emp.employee_no == "E00001" or emp.role == EmployeeRole.HEADQUARTERS:
                emp.password_hash = demo_hash
                emp.must_change_password = False
                print(f"DEMO_ACCOUNT_READY: {emp.employee_no} ({emp.role.value}) / {emp.name}")
        await db.commit()


async def main() -> None:
    try:
        await ensure_manager_and_seed()
    finally:
        await async_engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
