from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.colis.models import Colis, HistoriqueLivraison, PrioriteColis, StatutColis
from app.modules.livreurs.models import Livreur


class ColisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _base_query(self):
        return select(Colis).options(
            joinedload(Colis.client_expediteur),
            joinedload(Colis.destinataire),
            joinedload(Colis.zone),
            joinedload(Colis.livreur).joinedload(Livreur.zone),
        )

    def get_by_id(self, colis_id: int, *, include_historiques: bool = False) -> Colis | None:
        stmt = self._base_query().where(Colis.id == colis_id)
        if include_historiques:
            stmt = stmt.options(selectinload(Colis.historiques))
        return self.db.scalar(stmt)

    def get_historiques(self, colis_id: int) -> list[HistoriqueLivraison]:
        stmt = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.id_colis == colis_id)
            .order_by(asc(HistoriqueLivraison.date_changement), asc(HistoriqueLivraison.id))
        )
        return list(self.db.scalars(stmt).all())

    def list_paginated(
        self,
        *,
        page: int,
        size: int,
        sort_by: str,
        sort_order: str,
        statut: StatutColis | None = None,
        priorite: PrioriteColis | None = None,
        id_zone: int | None = None,
        ville_destination: str | None = None,
        id_livreur: int | None = None,
        id_client_expediteur: int | None = None,
        id_destinataire: int | None = None,
        search: str | None = None,
    ) -> tuple[list[Colis], int]:
        stmt = self._base_query()
        count_stmt = select(func.count(Colis.id)).select_from(Colis)

        filters = []
        if statut is not None:
            filters.append(Colis.statut == statut)
        if priorite is not None:
            filters.append(Colis.priorite == priorite)
        if id_zone is not None:
            filters.append(Colis.id_zone == id_zone)
        if ville_destination:
            filters.append(Colis.ville_destination.ilike(f"%{ville_destination.strip()}%"))
        if id_livreur is not None:
            filters.append(Colis.id_livreur == id_livreur)
        if id_client_expediteur is not None:
            filters.append(Colis.id_client_expediteur == id_client_expediteur)
        if id_destinataire is not None:
            filters.append(Colis.id_destinataire == id_destinataire)

        if search:
            pattern = f"%{search.strip()}%"
            stmt = (
                stmt.outerjoin(Colis.client_expediteur)
                .outerjoin(Colis.destinataire)
                .outerjoin(Colis.livreur)
            )
            count_stmt = (
                count_stmt.outerjoin(Colis.client_expediteur)
                .outerjoin(Colis.destinataire)
                .outerjoin(Colis.livreur)
            )
            filters.append(
                or_(
                    Colis.description.ilike(pattern),
                    Colis.ville_destination.ilike(pattern),
                    ClientExpediteur.nom.ilike(pattern),
                    ClientExpediteur.prenom.ilike(pattern),
                    ClientExpediteur.telephone.ilike(pattern),
                    Destinataire.nom.ilike(pattern),
                    Destinataire.prenom.ilike(pattern),
                    Destinataire.telephone.ilike(pattern),
                    Livreur.nom.ilike(pattern),
                    Livreur.prenom.ilike(pattern),
                )
            )

        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        sort_column = getattr(Colis, sort_by)
        order_fn = desc if sort_order == "desc" else asc
        stmt = stmt.order_by(order_fn(sort_column))

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size)

        items = list(self.db.scalars(stmt).unique().all())
        total = self.db.scalar(count_stmt) or 0
        return items, total

    def create_with_historique(
        self, colis: Colis, historique: HistoriqueLivraison
    ) -> Colis:
        self.db.add(colis)
        self.db.flush()  # Populate colis.id before linking historique
        historique.id_colis = colis.id
        self.db.add(historique)
        self.db.commit()
        return self.get_by_id(colis.id, include_historiques=True) or colis

    def update(self, colis: Colis, *, historique: HistoriqueLivraison | None = None) -> Colis:
        if historique is not None:
            self.db.add(historique)
        self.db.commit()
        return self.get_by_id(colis.id, include_historiques=True) or colis

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.commit()