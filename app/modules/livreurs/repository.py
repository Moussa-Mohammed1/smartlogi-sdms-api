from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.modules.livreurs.models import Livreur


class LivreurRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        stmt = (
            select(Livreur)
            .options(joinedload(Livreur.zone))
            .where(Livreur.id == livreur_id)
        )
        return self.db.scalar(stmt)

    def get_by_telephone(self, telephone: str) -> Livreur | None:
        stmt = select(Livreur).where(Livreur.telephone == telephone)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        *,
        page: int,
        size: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None,
        id_zone: int | None = None,
    ) -> tuple[list[Livreur], int]:
        stmt = select(Livreur).options(joinedload(Livreur.zone))
        count_stmt = select(func.count()).select_from(Livreur)

        if id_zone is not None:
            stmt = stmt.where(Livreur.id_zone == id_zone)
            count_stmt = count_stmt.where(Livreur.id_zone == id_zone)

        if search:
            pattern = f"%{search.strip()}%"
            condition = or_(
                Livreur.nom.ilike(pattern),
                Livreur.prenom.ilike(pattern),
                Livreur.telephone.ilike(pattern),
                Livreur.vehicule.ilike(pattern),
            )
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        sort_column = getattr(Livreur, sort_by)
        order_fn = desc if sort_order == "desc" else asc
        stmt = stmt.order_by(order_fn(sort_column))

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size)

        items = list(self.db.scalars(stmt).all())
        total = self.db.scalar(count_stmt) or 0
        return items, total

    def create(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.commit()
        self.db.refresh(livreur)
        return self.get_by_id(livreur.id) or livreur

    def update(self, livreur: Livreur) -> Livreur:
        self.db.commit()
        self.db.refresh(livreur)
        return self.get_by_id(livreur.id) or livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.commit()