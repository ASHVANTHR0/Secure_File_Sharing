from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, BigInteger
from sqlalchemy.sql import func
from backend.app.models.base import Base

class File(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String, unique=True, index=True, nullable=False) # Store the random UUID filename
    original_name = Column(String, nullable=False)
    mimetype = Column(String, nullable=False)
    size = Column(BigInteger, nullable=False)
    encrypted_symmetric_key = Column(String, nullable=False) # Hex encoded
    nonce = Column(String, nullable=False) # Hex encoded
    tag = Column(String, nullable=False) # Hex encoded for AES-GCM
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Share(Base):
    __tablename__ = "shares"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False)
    shared_with_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    permission_level = Column(String, default="read") # "read", "write"
