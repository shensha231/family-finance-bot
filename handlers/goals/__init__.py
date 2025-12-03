from .create import router as create_router
from .track import router as track_router
from .achievements import router as achievements_router

router = create_router
router.include_router(track_router)
router.include_router(achievements_router)

__all__ = ['router']