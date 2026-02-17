#!/usr/bin/env python
"""
Database setup and initialization script for Sellion
Run this script to initialize or reset the database
"""

import os
import sys
from app import app, db
from models import User, Campaign, Pitch, Lead, LeadScore, Scenario


def init_database():
    """Initialize the database with all tables"""
    with app.app_context():
        print("🔧 Creating database tables...")
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Create default user if none exists
        if User.query.count() == 0:
            default_user = User(
                username="demo",
                email="demo@sellion.com"
            )
            default_user.set_password("demo")
            db.session.add(default_user)
            db.session.commit()
            print(f"✅ Created default user: demo (password: demo)")
        
        # Display statistics
        print("\n📊 Database Statistics:")
        print(f"   Users: {User.query.count()}")
        print(f"   Campaigns: {Campaign.query.count()}")
        print(f"   Pitches: {Pitch.query.count()}")
        print(f"   Leads: {Lead.query.count()}")
        print(f"   Lead Scores: {LeadScore.query.count()}")
        print(f"   Scenarios: {Scenario.query.count()}")


def reset_database():
    """Drop all tables and recreate them"""
    with app.app_context():
        print("⚠️  Resetting database...")
        db.drop_all()
        print("✅ All tables dropped")
        init_database()
        print("✅ Database reset complete!")


def drop_database():
    """Drop all tables"""
    with app.app_context():
        print("⚠️  Dropping all tables...")
        db.drop_all()
        print("✅ All tables dropped")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "init":
            init_database()
        elif command == "reset":
            reset_database()
        elif command == "drop":
            drop_database()
        else:
            print("Usage: python setup_db.py [command]")
            print("Commands:")
            print("  init   - Initialize database tables")
            print("  reset  - Drop and recreate all tables")
            print("  drop   - Drop all tables")
    else:
        init_database()
