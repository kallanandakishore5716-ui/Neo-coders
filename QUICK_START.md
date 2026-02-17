# Sellion Database - Quick Start Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies (Already Done ✅)
```bash
pip install -r requirements.txt
```

The following were installed:
- Flask-SQLAlchemy 3.1.1
- Flask-Migrate 4.1.0
- SQLAlchemy 2.0.46

### Step 2: Initialize Database (Already Done ✅)
```bash
python setup_db.py init
```

Creates:
- `sellion.db` database file
- All 6 tables (User, Campaign, Pitch, Lead, LeadScore, Scenario)
- Default user account (demo / demo)

### Step 3: Run Your Application
```bash
python app.py
```

Visit: http://localhost:5000

---

## 📍 What Happens Now

### When You Generate Content:

#### 1. Create a Campaign
- Go to `/campaign`
- Fill in product, audience, platforms
- Click submit
- **Database saves automatically** ✅
- See success: "Campaign saved (ID: 1)"

#### 2. Create a Pitch  
- Go to `/pitch`
- Fill in product, persona, industry, etc.
- Click submit
- **Database saves automatically** ✅
- See success: "Pitch saved (ID: 1)"

#### 3. Score a Lead
- Go to `/lead-scoring`
- Fill in lead name, budget, need, urgency
- Click submit
- **Database saves automatically** ✅
- See success: "Lead and scoring saved (ID: 1)"

---

## 🔍 Retrieve Saved Data

### Web API
```bash
# Get all campaigns
curl http://localhost:5000/api/campaigns

# Get specific campaign
curl http://localhost:5000/api/campaigns/1

# Get all leads
curl http://localhost:5000/api/leads

# Get specific lead with scoring
curl http://localhost:5000/api/leads/1

# See database stats
curl http://localhost:5000/api/stats
```

### Python Script Example
```python
from app import app, db
from models import Campaign, Pitch, Lead

with app.app_context():
    # Get all campaigns
    campaigns = Campaign.query.all()
    for c in campaigns:
        print(f"Campaign {c.id}: {c.product}")
    
    # Get a specific campaign
    c = Campaign.query.get(1)
    print(f"Result: {c.campaign_result}")
    
    # Get all leads with scores
    leads = Lead.query.all()
    for l in leads:
        if l.score:
            print(f"{l.name}: Score {l.score.score}")
```

---

## 📊 Database Structure

```
sellion.db
├── users (1 record)
│   └── id=1 (demo account)
├── campaigns (grows as you create campaigns)
├── pitches (grows as you create pitches)
├── leads (grows as you score leads)
├── lead_scores (1:1 with leads)
└── scenarios (for future use)
```

---

## 🛠️ Database Operations

### See All Records
```bash
python -c "
from app import app
from models import User, Campaign, Pitch, Lead, LeadScore

with app.app_context():
    print('Users:', User.query.count())
    print('Campaigns:', Campaign.query.count())
    print('Pitches:', Pitch.query.count())
    print('Leads:', Lead.query.count())
    print('Scores:', LeadScore.query.count())
"
```

### Reset Database (Deletes All Data!)
```bash
python setup_db.py reset
```

### Backup Database
```bash
cp sellion.db sellion.db.backup
```

### Restore Database
```bash
cp sellion.db.backup sellion.db
```

---

## 📝 Database File Location

**Path**: `C:\Users\KISHORE\#Neo Coders\sellion.db`

**Size**: ~80KB (grows with data)

**Type**: SQLite 3

You can open with any SQLite viewer:
- DB Browser for SQLite (desktop app)
- SQLite extension in VS Code
- Python sqlite3 module

---

## 🔑 Default Login Credentials

```
Username: demo
Email: demo@sellion.com
Password: demo
```

Used automatically for all records.

---

## ⚙️ Environment Variables (Optional)

Create a `.env` file to customize:

```env
# Use PostgreSQL instead of SQLite
DATABASE_URL=postgresql://user:password@localhost/sellion

# Flask settings
SECRET_KEY=your-secret-key-here
GROQ_API_KEY=your-groq-api-key

# Flask-SQLAlchemy
SQLALCHEMY_ECHO=False
SQLALCHEMY_TRACK_MODIFICATIONS=False
```

---

## 🐛 Troubleshooting

### Database Not Creating
**Error**: `No module named 'flask_sqlalchemy'`
**Solution**: 
```bash
pip install -r requirements.txt
```

### Can't Find Database File
**Check**: Current directory
```bash
python -c "import os; print(os.getcwd())"
```

### Database Locked
**Solution**: Restart Flask application
```bash
# Ctrl+C to stop
python app.py  # Start again
```

### Want to Use PostgreSQL
1. Install PostgreSQL locally
2. Create database: `CREATE DATABASE sellion;`
3. Add to `.env`:
   ```env
   DATABASE_URL=postgresql://user:password@localhost/sellion
   ```
4. Run: `python setup_db.py reset`

---

## 📈 Next: Production Deployment

When ready for production:

1. **Switch Database**:
   ```bash
   # Install PostgreSQL driver
   pip install psycopg2
   
   # Update DATABASE_URL in .env
   DATABASE_URL=postgresql://...
   
   # Reset database
   python setup_db.py reset
   ```

2. **Setup Backups**:
   - Daily backup of sellion.db
   - Or PostgreSQL automated backups

3. **Monitor**:
   - Check `/api/stats` regularly
   - Monitor database file size
   - Log important operations

4. **Scaling**:
   - Add database indexes for speed
   - Archive old data
   - Use PostgreSQL for better performance

---

## 🎯 Summary

✅ Database is initialized and ready  
✅ Campaigns, pitches, leads auto-save  
✅ Retrieve data via REST API  
✅ Built-in backup/restore capability  
✅ Scalable to production

**Everything is ready to go!** Start using the application and watch your data accumulate. 🎉

See `DATABASE_SETUP.md` for complete technical documentation.
