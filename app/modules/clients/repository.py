from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.modules.clients.models import ClientExpediteur, Destinataire


class ClientExpediteurRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, client_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, client_id)

    def get_by_email(self, email: str) -> ClientExpediteur | None:
        stmt = select(ClientExpediteur).where(ClientExpediteur.email == email)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        *,
        page: int,
        size: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None,
    ) -> tuple[list[ClientExpediteur], int]:
        stmt = select(ClientExpediteur)
        count_stmt = select(func.count()).select_from(ClientExpediteur)

        if search:
            pattern = f"%{search.strip()}%"
            condition = or_(
                ClientExpediteur.nom.ilike(pattern),
                ClientExpediteur.prenom.ilike(pattern),
                ClientExpediteur.email.ilike(pattern),
                ClientExpediteur.telephone.ilike(pattern),
            )
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        sort_column = getattr(ClientExpediteur, sort_by)
        order_fn = desc if sort_order == "desc" else asc
        stmt = stmt.order_by(order_fn(sort_column))

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size)

        items = list(self.db.scalars(stmt).all())
        total = self.db.scalar(count_stmt) or 0
        return items, total

    def create(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def update(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.commit()


class DestinataireRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, destinataire_id)

    def list_paginated(
        self,
        *,
        page: int,
        size: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None,
    ) -> tuple[list[Destinataire], int]:
        stmt = select(Destinataire)
        count_stmt = select(func.count()).select_from(Destinataire)

        if search:
            pattern = f"%{search.strip()}%"
            condition = or_(
                Destinataire.nom.ilike(pattern),
                Destinataire.prenom.ilike(pattern),
                Destinataire.email.ilike(pattern),
                Destinataire.telephone.ilike(pattern),
            )
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        sort_column = getattr(Destinataire, sort_by)
        order_fn = desc if sort_order == "desc" else asc
        stmt = stmt.order_by(order_fn(sort_column))

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size)

        items = list(self.db.scalars(stmt).all())
        total = self.db.scalar(count_stmt) or 0
        return items, total

    def create(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def update(self, destinataire: Destinataire) -> Destinataire:
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.commit()