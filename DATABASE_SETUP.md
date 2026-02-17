# Database Setup Guide - Sellion

## Overview

The Sellion application now includes a complete database setup with SQLite as the default database. This guide explains how to initialize, configure, and use the database.

## Database Configuration

### Default Configuration

The application uses SQLite by default with the following settings:

```
Database URL: sqlite:///sellion.db
Database File: sellion.db (created in the application root directory)
```

### Custom Database Configuration

To use a different database (PostgreSQL, MySQL, etc.), set the `DATABASE_URL` environment variable in your `.env` file:

```env
DATABASE_URL=postgresql://user:password@localhost/sellion
```

## Initialization

### Option 1: Automatic Initialization (Recommended)

The application automatically creates all tables when it starts. Simply run:

```bash
python app.py
```

### Option 2: Using Setup Script

For more control, use the provided `setup_db.py` script:

```bash
# Initialize database (creates tables and default user)
python setup_db.py init

# Reset database (drops and recreates all tables)
python setup_db.py reset

# Drop all tables (be careful!)
python setup_db.py drop
```

## Database Models

### User Model
Stores user account information with password hashing.

**Fields:**
- `id` - Primary key
- `username` - Unique username
- `email` - Unique email address
- `password_hash` - Hashed password
- `created_at` - Account creation timestamp
- `updated_at` - Last update timestamp

**Relationships:**
- Campaigns, Pitches, Leads, Lead Scores, Scenarios

### Campaign Model
Stores generated marketing campaigns.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to User
- `product` - Product name/description
- `audience` - Target audience description
- `platforms` - Marketing platforms (LinkedIn, email, etc.)
- `campaign_result` - AI-generated campaign content
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp

### Pitch Model
Stores generated sales pitches.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to User
- `product` - Product name
- `persona` - Customer persona
- `industry` - Target industry
- `company_size` - Target company size
- `budget_range` - Budget range
- `pitch_result` - AI-generated pitch content
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp

### Lead Model
Stores lead information.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to User
- `name` - Lead name
- `email` - Lead email
- `company` - Company name
- `budget` - Budget information
- `need` - Business need
- `urgency` - Urgency level
- `notes` - Additional notes
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp

### LeadScore Model
Stores lead qualification scores and assessments.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to User
- `lead_id` - Foreign key to Lead
- `score` - Qualification score (0-100)
- `assessment` - AI-generated assessment
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp

### Scenario Model
Stores sales simulation scenarios.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to User
- `title` - Scenario title
- `description` - Description
- `scenario_type` - Type (objection, closing, discovery, etc.)
- `content` - Scenario content
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp

## API Endpoints

### Campaign Management

**GET /api/campaigns**
- Get all saved campaigns
- Returns: Array of campaign summaries

**GET /api/campaigns/<id>**
- Get a specific campaign with full content
- Returns: Complete campaign object

**POST /api/campaign**
- Generate and save a new campaign
- Request body: `{ "product": "...", "audience": "...", "platforms": "..." }`
- Returns: Created campaign with ID

### Pitch Management

**GET /api/pitches**
- Get all saved pitches
- Returns: Array of pitch summaries

**GET /api/pitches/<id>**
- Get a specific pitch with full content
- Returns: Complete pitch object

**POST /api/pitch**
- Generate and save a new pitch
- Request body: `{ "product": "...", "persona": "...", "industry": "...", ... }`
- Returns: Created pitch with ID

### Lead Management

**GET /api/leads**
- Get all saved leads
- Returns: Array of lead summaries with scores

**GET /api/leads/<id>**
- Get a specific lead with its scoring details
- Returns: Complete lead and score objects

**POST /api/lead-score**
- Create a new lead and generate its score
- Request body: `{ "name": "...", "budget": "...", "need": "...", "urgency": "..." }`
- Returns: Created lead and score with ID

### Database Statistics

**GET /api/stats**
- Get database statistics
- Returns: Object with counts of all model types

### Database Management

**POST /api/db/reset**
- Reset the database (drops and recreates all tables)
- ⚠️ **Warning:** This will delete all data

## Default Setup

**Default User Credentials (automatically created):**
- Username: `default`
- Email: `default@sellion.com`
- Password: `default`

## Environment Variables

Add these to your `.env` file:

```env
# Database Configuration
DATABASE_URL=sqlite:///sellion.db

# Existing Sellion Configuration
GROQ_API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here
```

## Usage Examples

### Creating a Campaign (saves to database)

```bash
curl -X POST http://localhost:5000/api/campaign \
  -H "Content-Type: application/json" \
  -d '{
    "product": "Sellion AI Sales Platform",
    "audience": "B2B SaaS SDR Teams",
    "platforms": "LinkedIn, Email"
  }'
```

### Retrieving All Campaigns

```bash
curl http://localhost:5000/api/campaigns
```

### Getting Database Stats

```bash
curl http://localhost:5000/api/stats
```

## Performance Considerations

- The default SQLite database is suitable for development and small deployments
- For production with high traffic, consider PostgreSQL or MySQL
- Enable query caching for frequently accessed campaigns/pitches
- Consider adding indexes on `user_id` and `created_at` fields for large datasets

## Troubleshooting

### Database File Not Created
- Ensure the application root directory is writable
- Check that you have proper permissions
- Verify the `DATABASE_URL` configuration

### Connection Errors
- Check that PostgreSQL/MySQL server is running (if using remote DB)
- Verify database credentials in `DATABASE_URL`
- Ensure database and user exist

### Tables Not Being Created
- Run `python setup_db.py init` manually
- Check application logs for SQL errors
- Verify `models.py` is in the same directory as `app.py`

## Backup and Recovery

### Backup SQLite Database

```bash
cp sellion.db sellion.db.backup
```

### Restore SQLite Database

```bash
cp sellion.db.backup sellion.db
```

## Next Steps

1. ✅ Initialize the database using `python setup_db.py init`
2. Start the application: `python app.py`
3. Generate campaigns, pitches, and lead scores - they're automatically saved!
4. Query saved data via the `/api/*` endpoints
5. Monitor database size and performance as needed

---

For more information, see the main README.md file.
