from .members import router as members_router
from .budget import router as budget_router
from .permissions import router as permissions_router

router = members_router
router.include_router(budget_router)
router.include_router(permissions_router)

__all__ = ['router']