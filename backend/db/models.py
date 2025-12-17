from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String, unique=True, index=True)
    name = Column(String)
    email = Column(String)
    phone = Column(String)
    language = Column(String, default="en")
    preferred_channel = Column(String, default="email")  # email, sms, call
    time_window_start = Column(String, default="09:00")
    time_window_end = Column(String, default="17:00")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    telemetry_events = relationship("TelemetryEvent", back_populates="customer")
    bookings = relationship("Booking", back_populates="customer")

class TelemetryEvent(Base):
    __tablename__ = "telemetry_events"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    speed = Column(Float)
    engine_temperature = Column(Float)
    fuel_efficiency = Column(Float)
    ambient_temperature = Column(Float)
    rpm = Column(Float)
    brake_events = Column(Integer)
    anomaly_type = Column(String, nullable=True)
    anomaly_detected = Column(Boolean, default=False)
    anomaly_score = Column(Float, default=0.0)
    
    customer = relationship("Customer", back_populates="telemetry_events")
    features = relationship("Feature", back_populates="telemetry_event")
    alerts = relationship("Alert", back_populates="telemetry_event")

class Feature(Base):
    __tablename__ = "features"
    
    id = Column(Integer, primary_key=True, index=True)
    telemetry_id = Column(Integer, ForeignKey("telemetry_events.id"))
    feature_name = Column(String)
    feature_value = Column(Float)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    telemetry_event = relationship("TelemetryEvent", back_populates="features")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    telemetry_id = Column(Integer, ForeignKey("telemetry_events.id"))
    risk_score = Column(Float)
    risk_level = Column(String)  # low, medium, high, critical
    predicted_component = Column(String)
    prediction_details = Column(JSON)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    telemetry_event = relationship("TelemetryEvent", back_populates="alerts")
    bookings = relationship("Booking", back_populates="alert")

class ServiceSlot(Base):
    __tablename__ = "service_slots"
    
    id = Column(Integer, primary_key=True, index=True)
    service_center = Column(String)
    slot_date = Column(DateTime)
    slot_time = Column(String)
    available = Column(Boolean, default=True)
    distance_km = Column(Float)
    load_factor = Column(Float, default=0.5)  # 0 to 1
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    bookings = relationship("Booking", back_populates="service_slot")

class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(String, unique=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    slot_id = Column(Integer, ForeignKey("service_slots.id"))
    status = Column(String, default="scheduled")  # scheduled, completed, cancelled
    booking_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completion_date = Column(DateTime, nullable=True)
    
    customer = relationship("Customer", back_populates="bookings")
    alert = relationship("Alert", back_populates="bookings")
    service_slot = relationship("ServiceSlot", back_populates="bookings")
    feedback = relationship("Feedback", back_populates="booking", uselist=False)

class RCACase(Base):
    __tablename__ = "rca_cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, unique=True, index=True)
    component = Column(String)
    symptoms = Column(JSON)
    root_cause = Column(Text)
    solution = Column(Text)
    embedding_vector = Column(JSON)  # Store as JSON array
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"))
    csat_score = Column(Integer)  # 1-5
    technician_notes = Column(Text)
    actual_issue = Column(String)
    resolution_time = Column(Float)  # in hours
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    booking = relationship("Booking", back_populates="feedback")

class SecurityAudit(Base):
    __tablename__ = "security_audit"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String)  # validation, blocked, approved
    request_data = Column(JSON)
    risk_assessment = Column(String)
    action_taken = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
