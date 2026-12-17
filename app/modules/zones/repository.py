from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone

class ZoneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        stmt = select(Zone).where(Zone.code_postal == code_postal)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        *,
        page: int,
        size: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None,
    ) -> tuple[list[Zone], int]:
        stmt = select(Zone)
        count_stmt = select(func.count()).select_from(Zone)

        if search:
            pattern = f"%{search.strip()}%"
            condition = Zone.nom.ilike(pattern) | Zone.code_postal.ilike(pattern)
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        sort_column = getattr(Zone, sort_by)
        order_fn = desc if sort_order == "desc" else asc
        stmt = stmt.order_by(order_fn(sort_column))

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size)

        items = list(self.db.scalars(stmt).all())
        total = self.db.scalar(count_stmt) or 0
        return items, total

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def update(self, zone: Zone) -> Zone:
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()