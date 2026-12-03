"""Admin-only HTML views."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.config import get_db
from src.database.models import User
from src.schemas.users import UserRole
from src.services.users import list_users
from src.templating import render
from src.utils.auth import get_current_user

router = APIRouter(prefix="/admin")


@router.get("")
def admin_home(
    request: Request,
    user: User | None = Depends(get_current_user),
):
    if user is None:
        return RedirectResponse("/auth/login?next=/admin", status_code=303)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")

    return RedirectResponse("/admin/users", status_code=303)


@router.get("/users")
async def admin_users(
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    if user is None:
        return RedirectResponse("/auth/login?next=/admin/users", status_code=303)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")

    return render(
        request,
        "pages/admin.html",
        page_title="Accounts",
        accounts=await list_users(db),
        user=user,
    )
