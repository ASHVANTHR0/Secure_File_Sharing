from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from backend.app.db.session import get_db
from backend.app.api.auth import get_current_user
from backend.app.models.user import User
from backend.app.services.file_service import file_service
from backend.app.models.file import File as FileModel, Share
from backend.app.schemas.share import ShareRequest

router = APIRouter()

class FileResponse(BaseModel):
    id: int
    original_name: str
    mimetype: str
    size: int

    class Config:
        from_attributes = True

@router.post("/upload", response_model=FileResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await file_service.save_file(db, file, current_user.id)

@router.get("/", response_model=List[FileResponse])
async def list_files(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(FileModel).where(FileModel.owner_id == current_user.id))
    return result.scalars().all()

@router.get("/download/{file_id}")
async def download_file(
    file_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    content, filename, error = await file_service.get_file_content(db, file_id, current_user.id)
    if error:
        raise HTTPException(status_code=403 if error == "Unauthorized" else 404, detail=error)

    return Response(
        content=content,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.post("/share/{file_id}")
async def share_file(
    file_id: int,
    share_in: ShareRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if file exists and belongs to current user
    result = await db.execute(select(FileModel).where(FileModel.id == file_id, FileModel.owner_id == current_user.id))
    file = result.scalars().first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found or unauthorized")

    # Check if user to share with exists
    user_result = await db.execute(select(User).where(User.username == share_in.username))
    target_user = user_result.scalars().first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check if already shared
    share_result = await db.execute(select(Share).where(Share.file_id == file_id, Share.shared_with_id == target_user.id))
    if share_result.scalars().first():
        raise HTTPException(status_code=400, detail="File already shared with this user")

    new_share = Share(
        file_id=file_id,
        shared_with_id=target_user.id,
        permission_level=share_in.permission_level
    )
    db.add(new_share)
    await db.commit()
    return {"message": f"File shared with {share_in.username}"}

@router.delete("/{file_id}")
async def delete_file(
    file_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    error = await file_service.delete_file(db, file_id, current_user.id)
    if error:
        raise HTTPException(status_code=403 if error == "Unauthorized" else 404, detail=error)
    return {"message": "File deleted"}

@router.get("/shared", response_model=List[FileResponse])
async def list_shared_files(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(FileModel).join(Share).where(Share.shared_with_id == current_user.id)
    )
    return result.scalars().all()

