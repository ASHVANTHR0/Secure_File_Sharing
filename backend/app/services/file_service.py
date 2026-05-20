import os
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import UploadFile
from backend.app.models.file import File
from backend.app.core.config import settings
from backend.app.services.encryption import encryption_service

class FileService:
    @staticmethod
    async def save_file(db: AsyncSession, upload_file: UploadFile, owner_id: int) -> File:
        content = await upload_file.read()
        key = encryption_service.generate_key()
        ciphertext, nonce, tag = encryption_service.encrypt_data(content, key)
        
        file_uuid = str(uuid.uuid4())
        file_path = os.path.join(settings.UPLOAD_DIR, file_uuid)
        
        # Ensure upload dir exists
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        with open(file_path, "wb") as f:
            f.write(ciphertext)
            
        new_file = File(
            owner_id=owner_id,
            filename=file_uuid,
            original_name=upload_file.filename,
            mimetype=upload_file.content_type,
            size=len(content),
            encrypted_symmetric_key=key.hex(),
            nonce=nonce.hex(),
            tag=tag.hex()
        )
        
        db.add(new_file)
        await db.commit()
        await db.refresh(new_file)
        return new_file

    @staticmethod
    async def get_file_content(db: AsyncSession, file_id: int, user_id: int) -> tuple[bytes, str, str]:
        result = await db.execute(select(File).where(File.id == file_id))
        file_record = result.scalars().first()
        
        if not file_record:
            return None, None, "File not found"
        
        # Check permissions (simplified for now: only owner)
        if file_record.owner_id != user_id:
            # Check shares
            from backend.app.models.file import Share
            share_result = await db.execute(
                select(Share).where(Share.file_id == file_id, Share.shared_with_id == user_id)
            )
            if not share_result.scalars().first():
                return None, None, "Unauthorized"
            
        file_path = os.path.join(settings.UPLOAD_DIR, file_record.filename)
        with open(file_path, "rb") as f:
            ciphertext = f.read()
            
        key = bytes.fromhex(file_record.encrypted_symmetric_key)
        nonce = bytes.fromhex(file_record.nonce)
        tag = bytes.fromhex(file_record.tag)
        
        try:
            decrypted_data = encryption_service.decrypt_data(ciphertext, key, nonce, tag)
            return decrypted_data, file_record.original_name, None
        except Exception as e:
            return None, None, f"Decryption failed: {str(e)}"

    @staticmethod
    async def delete_file(db: AsyncSession, file_id: int, owner_id: int) -> str | None:
        from backend.app.models.file import Share
        result = await db.execute(select(File).where(File.id == file_id))
        file_record = result.scalars().first()

        if not file_record:
            return "File not found"
        if file_record.owner_id != owner_id:
            return "Unauthorized"

        # Delete share rows first (no cascade defined)
        shares = await db.execute(select(Share).where(Share.file_id == file_id))
        for share in shares.scalars().all():
            await db.delete(share)

        file_path = os.path.join(settings.UPLOAD_DIR, file_record.filename)
        await db.delete(file_record)
        await db.commit()

        if os.path.exists(file_path):
            os.remove(file_path)

        return None

file_service = FileService()
