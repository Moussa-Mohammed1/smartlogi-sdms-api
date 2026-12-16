from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.livreurs.models import Livreur

class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    code_postal: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)

    livreurs: Mapped[list[Livreur]] = relationship(back_populates="zone")
    colis: Mapped[list[Colis]] = relationship(back_populates="zone")