import sqlite3

DB_NAME = 'volunteer_matcher.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create tables if they don't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS volunteers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            skills TEXT,
            interests TEXT,
            location TEXT,
            availability TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            required_skills TEXT,
            category TEXT,
            location TEXT,
            date TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            volunteer_id INTEGER,
            campaign_id INTEGER,
            match_score REAL,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY(volunteer_id) REFERENCES volunteers(id),
            FOREIGN KEY(campaign_id) REFERENCES campaigns(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def add_volunteer(name, skills, interests, location, availability):
    """Add a new volunteer and return their auto-generated ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO volunteers (name, skills, interests, location, availability)
        VALUES (?, ?, ?, ?, ?)
    ''', (name, skills, interests, location, availability))
    conn.commit()
    volunteer_id = cursor.lastrowid
    conn.close()
    return volunteer_id

def add_campaign(title, description, required_skills, category, location, date):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO campaigns (title, description, required_skills, category, location, date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (title, description, required_skills, category, location, date))
    conn.commit()
    conn.close()

def get_all_volunteers():
    conn = get_db_connection()
    volunteers = conn.execute('SELECT * FROM volunteers').fetchall()
    conn.close()
    return volunteers

def get_all_campaigns():
    conn = get_db_connection()
    campaigns = conn.execute('SELECT * FROM campaigns').fetchall()
    conn.close()
    return campaigns

def add_match(volunteer_id, campaign_id, score):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO matches (volunteer_id, campaign_id, match_score)
        VALUES (?, ?, ?)
    ''', (volunteer_id, campaign_id, score))
    conn.commit()
    conn.close()

def clear_matches():
    conn = get_db_connection()
    conn.execute('DELETE FROM matches')
    conn.commit()
    conn.close()

def get_matches_for_volunteer(volunteer_id):
    """Return top 5 campaign matches for a given volunteer"""
    conn = get_db_connection()
    matches = conn.execute('''
        SELECT c.title, c.description, c.location, c.date, m.match_score
        FROM matches m
        JOIN campaigns c ON m.campaign_id = c.id
        WHERE m.volunteer_id = ?
        ORDER BY m.match_score DESC
        LIMIT 5
    ''', (volunteer_id,)).fetchall()
    conn.close()
    return matches

def get_match_stats():
    """Return stats for analytics dashboard"""
    conn = get_db_connection()
    
    total_volunteers = conn.execute('SELECT COUNT(*) FROM volunteers').fetchone()[0]
    total_campaigns = conn.execute('SELECT COUNT(*) FROM campaigns').fetchone()[0]
    
    avg_score = conn.execute('SELECT AVG(match_score) FROM matches').fetchone()[0]
    avg_score = round(avg_score * 100, 2) if avg_score else 0  # convert to percentage
    
    top_campaigns = conn.execute('''
        SELECT c.title, COUNT(*) as match_count
        FROM matches m
        JOIN campaigns c ON m.campaign_id = c.id
        GROUP BY c.id
        ORDER BY match_count DESC
        LIMIT 3
    ''').fetchall()
    
    conn.close()
    return {
        'total_volunteers': total_volunteers,
        'total_campaigns': total_campaigns,
        'avg_match_score': avg_score,
        'top_campaigns': top_campaigns
    }

def get_volunteer_by_id(volunteer_id):
    """Fetch a single volunteer by ID"""
    conn = get_db_connection()
    volunteer = conn.execute('SELECT * FROM volunteers WHERE id = ?', (volunteer_id,)).fetchone()
    conn.close()
    return volunteer