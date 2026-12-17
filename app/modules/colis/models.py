from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.clients.models import ClientExpediteur, Destinataire
    from app.modules.livreurs.models import Livreur
    from app.modules.zones.models import Zone


class StatutColis(str, enum.Enum):
    CREE = "créé"
    COLLECTE = "collecté"
    EN_STOCK = "en stock"
    EN_TRANSIT = "en transit"
    LIVRE = "livré"


class PrioriteColis(str, enum.Enum):
    BASSE = "basse"
    NORMALE = "normale"
    HAUTE = "haute"


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    poids: Mapped[float] = mapped_column(Float, nullable=False)
    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="statut_colis_enum"),
        nullable=False,
        default=StatutColis.CREE,
        index=True,
    )
    priorite: Mapped[PrioriteColis] = mapped_column(
        Enum(PrioriteColis, name="priorite_colis_enum"),
        nullable=False,
        default=PrioriteColis.NORMALE,
        index=True,
    )
    ville_destination: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    id_client_expediteur: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    client_expediteur: Mapped[ClientExpediteur] = relationship(back_populates="colis_expedies")
    destinataire: Mapped[Destinataire] = relationship(back_populates="colis_recus")
    zone: Mapped[Zone] = relationship(back_populates="colis")
    livreur: Mapped[Livreur | None] = relationship(back_populates="colis")
    historiques: Mapped[list[HistoriqueLivraison]] = relationship(
        back_populates="colis",
        cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.date_changement",
    )


class HistoriqueLivraison(Base):
    __tablename__ = "historiques_livraison"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    id_colis: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="statut_colis_enum"),
        nullable=False,
    )
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    commentaire: Mapped[str | None] = mapped_column(Text, nullable=True)

    colis: Mapped[Colis] = relationship(back_populates="historiques")