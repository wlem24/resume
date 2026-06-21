# ============================================================
# routers/auth.py — Auth Router Re-export
# ============================================================
# auth_utils.py contains BOTH the utility functions (hashing,
# JWT) AND the router with the auth endpoints.
#
# This file simply re-exports that router so main.py can import
# it cleanly with:
#   from routers.auth import router as auth_router
#
# Why this pattern?
# It keeps main.py consistent — all routers are imported from
# the routers/ package, regardless of where they are defined.
# ============================================================

from auth_utils import router  # noqa: F401  (imported for re-export)

__all__ = ["router"]
