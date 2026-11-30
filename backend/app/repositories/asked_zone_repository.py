"""Les zones demandées à la dernière extraction d'un dossier."""

import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document_page import AskedZone, DocumentPage
from app.models.dossier import DossierDocument
from app.schemas.dossier import AskedZoneIn, AskedZoneOut


def _pages_of(dossier_id: uuid.UUID):
    return (
        select(DocumentPage.id)
        .join(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
        .where(DossierDocument.dossier_id == dossier_id)
    )


class AskedZoneRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def clear(self, dossier_id: uuid.UUID) -> None:
        """**Sans valider** : dans la transaction de l'appelant."""
        await self.db.execute(delete(AskedZone).where(AskedZone.document_page_id.in_(_pages_of(dossier_id))))

    async def replace(self, dossier_id: uuid.UUID, zones: list[AskedZoneIn]) -> None:
        """Remplace les zones du dossier ; une page d'un autre dossier est ignorée."""
        await self.clear(dossier_id)
        own = set(await self.db.scalars(_pages_of(dossier_id)))
        for zone in zones:
            if zone.page_id in own:
                self.db.add(
                    AskedZone(
                        document_page_id=zone.page_id,
                        definition_id=zone.definition_id,
                        definition_name=zone.definition_name,
                        carried=zone.carried,
                        rects=[rect.model_dump() for rect in zone.rects],
                    )
                )
        await self.db.commit()

    async def of_dossier(self, dossier_id: uuid.UUID) -> list[AskedZoneOut]:
        rows = await self.db.scalars(
            select(AskedZone)
            .where(AskedZone.document_page_id.in_(_pages_of(dossier_id)))
            .order_by(AskedZone.definition_name, AskedZone.created_at)
        )
        return [
            AskedZoneOut(
                page_id=row.document_page_id,
                definition_name=row.definition_name,
                carried=row.carried,
                rects=row.rects,
            )
            for row in rows
        ]
