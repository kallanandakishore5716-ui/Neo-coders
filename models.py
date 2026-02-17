from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    campaigns = db.relationship("Campaign", backref="user", lazy=True, cascade="all, delete-orphan")
    pitches = db.relationship("Pitch", backref="user", lazy=True, cascade="all, delete-orphan")
    leads = db.relationship("Lead", backref="user", lazy=True, cascade="all, delete-orphan")
    lead_scores = db.relationship("LeadScore", backref="user", lazy=True, cascade="all, delete-orphan")
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f"<User {self.username}>"


class Campaign(db.Model):
    """Marketing campaign model"""
    __tablename__ = "campaigns"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    product = db.Column(db.String(255), nullable=False)
    audience = db.Column(db.Text, nullable=False)
    platforms = db.Column(db.String(255), nullable=False)
    campaign_result = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Campaign {self.id} - {self.product}>"


class Pitch(db.Model):
    """Sales pitch model"""
    __tablename__ = "pitches"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    product = db.Column(db.String(255), nullable=False)
    persona = db.Column(db.String(255), nullable=False)
    industry = db.Column(db.String(255), nullable=True)
    company_size = db.Column(db.String(100), nullable=True)
    budget_range = db.Column(db.String(100), nullable=True)
    pitch_result = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Pitch {self.id} - {self.product}>"


class Lead(db.Model):
    """Lead information model"""
    __tablename__ = "leads"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    company = db.Column(db.String(255), nullable=True)
    budget = db.Column(db.String(100), nullable=False)
    need = db.Column(db.Text, nullable=False)
    urgency = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    score = db.relationship("LeadScore", backref="lead", lazy=True, cascade="all, delete-orphan", uselist=False)
    
    def __repr__(self):
        return f"<Lead {self.id} - {self.name}>"


class LeadScore(db.Model):
    """Lead scoring result model"""
    __tablename__ = "lead_scores"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    lead_id = db.Column(db.Integer, db.ForeignKey("leads.id"), nullable=False, index=True)
    score = db.Column(db.Integer, nullable=True)
    assessment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<LeadScore {self.id} - Lead {self.lead_id}>"


class Scenario(db.Model):
    """Sales scenario simulation model"""
    __tablename__ = "scenarios"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    scenario_type = db.Column(db.String(100), nullable=False)  # e.g., 'objection', 'closing', 'discovery'
    content = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Scenario {self.id} - {self.title}>"
