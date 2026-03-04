#!/usr/bin/env python3
"""
Database models for Emergency Response System
"""

from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

Base = declarative_base()

class EmergencyIncident(Base):
    """Database model for storing emergency incidents"""
    
    __tablename__ = "emergency_incidents"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Audio and transcription data
    audio_file_path = Column(String(500), nullable=True)
    transcript_original = Column(Text, nullable=True)
    transcript_translated = Column(Text, nullable=True)
    language_detected = Column(String(50), nullable=True)
    transcription_confidence = Column(Float, nullable=True)
    
    # Classification data
    emergency_type = Column(String(100), nullable=False)
    classification_confidence = Column(Float, nullable=False)
    
    # Priority and urgency
    priority_level = Column(String(20), nullable=False)  # Critical, High, Medium, Low
    urgency_score = Column(Float, nullable=False)
    negation_score = Column(Float, nullable=True)
    speculation_score = Column(Float, nullable=True)
    
    # Location data
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location_address = Column(String(500), nullable=True)
    google_maps_url = Column(String(500), nullable=True)
    
    # Dispatch information
    primary_agency = Column(String(100), nullable=False)
    secondary_agencies = Column(JSON, nullable=True)  # List of agencies
    equipment_needed = Column(JSON, nullable=True)    # List of equipment
    response_time = Column(String(50), nullable=False)
    
    # Status tracking
    status = Column(String(50), default="pending", nullable=False)  # pending, dispatched, resolved
    dispatched_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    
    # Notification tracking
    notifications_sent = Column(JSON, nullable=True)  # List of sent notifications
    last_notification_sent = Column(DateTime, nullable=True)
    
    # Additional metadata
    caller_info = Column(JSON, nullable=True)  # Any caller identification info
    notes = Column(Text, nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary for JSON serialization"""
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "audio_file_path": self.audio_file_path,
            "transcript_original": self.transcript_original,
            "transcript_translated": self.transcript_translated,
            "language_detected": self.language_detected,
            "transcription_confidence": self.transcription_confidence,
            "emergency_type": self.emergency_type,
            "classification_confidence": self.classification_confidence,
            "priority_level": self.priority_level,
            "urgency_score": self.urgency_score,
            "negation_score": self.negation_score,
            "speculation_score": self.speculation_score,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "location_address": self.location_address,
            "google_maps_url": self.google_maps_url,
            "primary_agency": self.primary_agency,
            "secondary_agencies": self.secondary_agencies,
            "equipment_needed": self.equipment_needed,
            "response_time": self.response_time,
            "status": self.status,
            "dispatched_at": self.dispatched_at.isoformat() if self.dispatched_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "notifications_sent": self.notifications_sent,
            "last_notification_sent": self.last_notification_sent.isoformat() if self.last_notification_sent else None,
            "caller_info": self.caller_info,
            "notes": self.notes
        }

class NotificationLog(Base):
    """Database model for tracking notification attempts"""
    
    __tablename__ = "notification_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_id = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    notification_type = Column(String(50), nullable=False)  # email, sms, webhook
    recipient = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(50), nullable=False)  # sent, failed, pending
    error_message = Column(Text, nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "notification_type": self.notification_type,
            "recipient": self.recipient,
            "message": self.message,
            "status": self.status,
            "error_message": self.error_message
        }

# Database setup
def get_database_url():
    """Get database URL from environment or use SQLite as default"""
    db_url = os.getenv("DATABASE_URL", "sqlite:///emergency_response.db")
    return db_url

def create_database():
    """Create database and tables"""
    engine = create_engine(get_database_url())
    Base.metadata.create_all(engine)
    return engine

def get_session():
    """Get database session"""
    engine = create_engine(get_database_url())
    Session = sessionmaker(bind=engine)
    return Session()
