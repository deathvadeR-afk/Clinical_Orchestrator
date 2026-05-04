from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey, Float, Text, Boolean
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Study(Base):
    __tablename__ = "studies"

    id = Column(Integer, primary_key=True, index=True)
    protocol_id = Column(String, index=True)
    title = Column(String)
    phase = Column(String)
    therapeutic_area = Column(String)
    status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    protocol_documents = relationship("ProtocolDocument", back_populates="study")
    ecrf_specifications = relationship("ECRFSpecification", back_populates="study")
    review_queues = relationship("ReviewQueue", back_populates="study")
    feedback_logs = relationship("FeedbackLog", back_populates="study")
    data_queries = relationship("DataQuery", back_populates="study")
    patients = relationship("Patient", back_populates="study")
    sites = relationship("Site", back_populates="study")
    risk_scores = relationship("RiskScore", back_populates="study")


class ProtocolDocument(Base):
    __tablename__ = "protocol_documents"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"))
    filename = Column(String)
    file_path = Column(String)
    file_size = Column(Integer)
    processing_status = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    study = relationship("Study", back_populates="protocol_documents")
    ecrf_specifications = relationship("ECRFSpecification", back_populates="document")


class ECRFSpecification(Base):
    __tablename__ = "ecrf_specifications"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"))
    document_id = Column(Integer, ForeignKey("protocol_documents.id"))
    field_name = Column(String)
    cdash_variable = Column(String, index=True)
    data_type = Column(String)
    domain = Column(String, index=True)
    required = Column(Boolean, default=False)
    permissible_values = Column(Text)
    edit_check = Column(Text)
    confidence_score = Column(Float)
    validation_status = Column(String)
    rave_ecrf_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    study = relationship("Study", back_populates="ecrf_specifications")
    document = relationship("ProtocolDocument", back_populates="ecrf_specifications")


class ReviewQueue(Base):
    __tablename__ = "review_queue"

    id = Column(Integer, primary_key=True, index=True)
    agent_type = Column(String)
    item_id = Column(Integer)
    study_id = Column(Integer, ForeignKey("studies.id"))
    item_data = Column(Text)
    confidence_score = Column(Float)
    status = Column(String)
    rejection_reason = Column(Text)
    correction_context = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

    study = relationship("Study", back_populates="review_queues")


class FeedbackLog(Base):
    __tablename__ = "feedback_log"

    id = Column(Integer, primary_key=True, index=True)
    agent_type = Column(String)
    study_id = Column(Integer, ForeignKey("studies.id"))
    original_extraction = Column(Text)
    correction = Column(Text)
    reviewer_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    embedded_at = Column(DateTime)

    study = relationship("Study", back_populates="feedback_logs")
    reviewer = relationship("User", back_populates="feedback_logs")


class DataQuery(Base):
    __tablename__ = "data_queries"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"))
    patient_id = Column(Integer, ForeignKey("patients.id"))
    field_name = Column(String)
    query_text = Column(Text)
    severity = Column(String)
    status = Column(String)
    auto_closed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime)

    study = relationship("Study", back_populates="data_queries")
    patient = relationship("Patient", back_populates="data_queries")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"))
    site_id = Column(Integer, ForeignKey("sites.id"))
    patient_code = Column(String, unique=True, index=True)
    enrollment_date = Column(DateTime)
    status = Column(String)

    study = relationship("Study", back_populates="patients")
    site = relationship("Site", back_populates="patients")
    data_queries = relationship("DataQuery", back_populates="patient")


class Site(Base):
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"))
    site_code = Column(String, unique=True, index=True)
    site_name = Column(String)
    country = Column(String)
    region = Column(String)
    risk_score = Column(Float)
    risk_level = Column(String)

    study = relationship("Study", back_populates="sites")
    patients = relationship("Patient", back_populates="site")
    risk_scores = relationship("RiskScore", back_populates="site")
    site_alerts = relationship("SiteAlert", back_populates="site")


class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"))
    study_id = Column(Integer, ForeignKey("studies.id"))
    score = Column(Float)
    contributing_factors = Column(Text)
    shap_values = Column(Text)
    computed_at = Column(DateTime, default=datetime.utcnow)

    site = relationship("Site", back_populates="risk_scores")
    study = relationship("Study", back_populates="risk_scores")


class SiteAlert(Base):
    __tablename__ = "site_alerts"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"))
    alert_type = Column(String)
    severity = Column(String)
    narrative = Column(Text)
    acknowledged = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    site = relationship("Site", back_populates="site_alerts")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String)
    record_id = Column(Integer)
    action = Column(String)
    old_value = Column(Text)
    new_value = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    role = Column(String)
    name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    feedback_logs = relationship("FeedbackLog", back_populates="reviewer")
    audit_logs = relationship("AuditLog", back_populates="user")
