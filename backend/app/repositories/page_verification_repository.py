"""Les pages vérifiées en entier : un journal en ajout seul, dont la dernière ligne de chaque page fait foi."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document_page import DocumentPage, PageVerification
from app.models.dossier import Dossier, DossierDocument
from app.schemas.dossier import PageVerificationOut


def _out(row: PageVerification) -> PageVerificationOut:
    return PageVerificationOut(
        page_id=row.document_page_id,
        verified=row.verified,
        user_id=row.user_id,
        analyse_version=row.analyse_version,
        created_at=row.created_at,
    )


class PageVerificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _query(self, dossier_id: uuid.UUID):
        return (
            select(PageVerification)
            .join(DocumentPage, DocumentPage.id == PageVerification.document_page_id)
            .join(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
            .where(DossierDocument.dossier_id == dossier_id)
            .order_by(PageVerification.created_at, PageVerification.id)
        )

    async def verified_pages(self, dossier_id: uuid.UUID) -> list[PageVerificationOut]:
        """Les pages du dossier actuellement vérifiées, chacune avec qui et quand."""
        latest = {row.document_page_id: row for row in await self.db.scalars(self._query(dossier_id))}
        return [_out(row) for row in latest.values() if row.verified]

    async def history(self, dossier_id: uuid.UUID, page_id: uuid.UUID) -> list[PageVerificationOut]:
        query = self._query(dossier_id).where(PageVerification.document_page_id == page_id)
        return [_out(row) for row in await self.db.scalars(query)]

    async def record(
        self, dossier_id: uuid.UUID, page_id: uuid.UUID, *, verified: bool, user_id: str
    ) -> PageVerificationOut | None:
        """Ajoute la décision, sauf si elle ne change rien ; None si la page n'est pas de ce dossier."""
        version = (
            await self.db.execute(
                select(Dossier.analyse_version)
                .join(DossierDocument, DossierDocument.dossier_id == Dossier.id)
                .join(DocumentPage, DocumentPage.dossier_document_id == DossierDocument.id)
                .where(Dossier.id == dossier_id, DocumentPage.id == page_id)
            )
        ).first()
        if version is None:
            return None
        past = await self.history(dossier_id, page_id)
        if past and past[-1].verified == verified:
            return past[-1]
        row = PageVerification(document_page_id=page_id, verified=verified, user_id=user_id, analyse_version=version[0])
        self.db.add(row)
        await self.db.commit()
        await self.db.refresh(row)
        return _out(row)
