from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    # relación con Prediction
    predictions = relationship(
        "Prediction",
        back_populates="upload",
        lazy="raise"  
    )


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"), nullable=False)
    endpoint = Column(String, nullable=False)
    result = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # relación inversa
    upload = relationship(
        "Upload",
        back_populates="predictions",
        lazy="raise"
    )


