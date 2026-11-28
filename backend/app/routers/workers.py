from fastapi import APIRouter, Depends

from app.config import WorkerNoticeSettings
from app.core.security.admin import require_admin
from app.core.security.factory import get_current_user
from app.schemas.worker import CapabilityOut, CapabilityStateOut
from app.services import worker_presence

admin_router = APIRouter(prefix="/admin/workers", tags=["Admin"], dependencies=[Depends(require_admin)])
router = APIRouter(prefix="/workers", tags=["Workers"], dependencies=[Depends(get_current_user)])


@admin_router.get("", response_model=list[CapabilityOut])
async def list_workers() -> list[CapabilityOut]:
    """Capacités, états et instances. Toujours 200 : un Redis illisible donne l'état `unknown`."""
    return await worker_presence.capabilities()


@router.get("/capabilities", response_model=list[CapabilityStateOut])
async def list_capabilities() -> list[CapabilityStateOut]:
    """Les seules capacités à signaler (absentes ou dégradées), sans détail d'infrastructure. Vide si les messages sont
    désactivés."""
    if not WorkerNoticeSettings().WORKER_NOTICES_ENABLED:
        return []
    return [
        CapabilityStateOut(capability=c.capability, state=c.state)
        for c in await worker_presence.capabilities()
        if c.state in ("absent", "degraded")
    ]
