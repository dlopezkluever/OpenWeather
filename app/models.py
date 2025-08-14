from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class SavedAOI(Base):
    """
    Table for storing saved Areas of Interest (AOI) with user email and trigger criteria.
    Users can save AOI polygons to receive regular weather updates.
    """
    __tablename__ = "saved_aois"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_polygon = Column(Text, nullable=False)  # JSON string of polygon coordinates
    user_email = Column(String(255), nullable=False)
    trigger_criteria = Column(Text, nullable=True)  # Natural language trigger text
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)  # For soft deletion
    
    def __repr__(self):
        return f"<SavedAOI(id={self.id}, email={self.user_email}, active={self.is_active})>"


class TaskingRequest(Base):
    """
    Table for storing tasking requests with AOI polygon, timeframe, and user email.
    Users receive notifications when weather changes that could affect their tasking.
    """
    __tablename__ = "tasking_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_polygon = Column(Text, nullable=False)  # JSON string of polygon coordinates
    user_email = Column(String(255), nullable=False)
    timeframe_start = Column(DateTime(timezone=True), nullable=False)
    timeframe_end = Column(DateTime(timezone=True), nullable=False)
    sensor_type = Column(String(50), nullable=True)  # optical, SAR, stereo
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)  # For tracking active requests
    
    def __repr__(self):
        return f"<TaskingRequest(id={self.id}, email={self.user_email}, timeframe={self.timeframe_start} to {self.timeframe_end})>" 