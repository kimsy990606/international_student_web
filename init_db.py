#!/usr/bin/env python3
"""Database initialization script for PostgreSQL (Supabase) or SQLite (local)."""

import os
import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.environ.get('DATABASE_URL')
USE_POSTGRES = DATABASE_URL and DATABASE_URL.startswith('postgres')

if USE_POSTGRES:
    import psycopg2

# PostgreSQL Schema
POSTGRES_SCHEMA = """
DROP TABLE IF EXISTS reports CASCADE;
DROP TABLE IF EXISTS post_views_daily CASCADE;
DROP TABLE IF EXISTS comments CASCADE;
DROP TABLE IF EXISTS posts CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nickname VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP NOT NULL,
    last_login_at TIMESTAMP
);

CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    type VARCHAR(50) NOT NULL CHECK(type IN ('jobs','culture','academic','lecture_review','free','gathering')),
    theme_tag VARCHAR(50) CHECK(theme_tag IN ('Drinking','IRL_Games','PC_Games','Study','Team_Recruitment','Language_Exchange') OR theme_tag IS NULL),
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    author_user_id INTEGER NOT NULL REFERENCES users(id),
    author_nickname_snapshot VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP,
    views_total INTEGER NOT NULL DEFAULT 0,
    comments_count INTEGER NOT NULL DEFAULT 0,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP
);

CREATE TABLE comments (
    id SERIAL PRIMARY KEY,
    post_id INTEGER NOT NULL REFERENCES posts(id),
    author_user_id INTEGER NOT NULL REFERENCES users(id),
    author_nickname_snapshot VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP
);

CREATE TABLE post_views_daily (
    id SERIAL PRIMARY KEY,
    post_id INTEGER NOT NULL REFERENCES posts(id),
    view_date DATE NOT NULL,
    views_count INTEGER NOT NULL DEFAULT 0,
    UNIQUE(post_id, view_date)
);

CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    target_type VARCHAR(20) NOT NULL CHECK(target_type IN ('post','comment')),
    post_id INTEGER REFERENCES posts(id),
    comment_id INTEGER REFERENCES comments(id),
    reporter_user_id INTEGER NOT NULL REFERENCES users(id),
    reason TEXT,
    created_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_posts_type_created_at ON posts(type, created_at DESC);
CREATE INDEX idx_posts_search_title ON posts(title);
CREATE INDEX idx_comments_post_id_created_at ON comments(post_id, created_at);
CREATE INDEX idx_post_views_daily_date ON post_views_daily(view_date, post_id);
"""

# SQLite Schema
SQLITE_SCHEMA = """
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS post_views_daily;
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS posts;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    nickname TEXT UNIQUE NOT NULL,
    created_at DATETIME NOT NULL,
    last_login_at DATETIME
);

CREATE TABLE posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK(type IN ('jobs','culture','academic','lecture_review','free','gathering')),
    theme_tag TEXT CHECK(theme_tag IN ('Drinking','IRL_Games','PC_Games','Study','Team_Recruitment','Language_Exchange') OR theme_tag IS NULL),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    author_user_id INTEGER NOT NULL,
    author_nickname_snapshot TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME,
    views_total INTEGER NOT NULL DEFAULT 0,
    comments_count INTEGER NOT NULL DEFAULT 0,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    deleted_at DATETIME,
    FOREIGN KEY (author_user_id) REFERENCES users(id)
);

CREATE TABLE comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    author_user_id INTEGER NOT NULL,
    author_nickname_snapshot TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    deleted_at DATETIME,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (author_user_id) REFERENCES users(id)
);

CREATE TABLE post_views_daily (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    view_date DATE NOT NULL,
    views_count INTEGER NOT NULL DEFAULT 0,
    UNIQUE(post_id, view_date),
    FOREIGN KEY (post_id) REFERENCES posts(id)
);

CREATE TABLE reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_type TEXT NOT NULL CHECK(target_type IN ('post','comment')),
    post_id INTEGER,
    comment_id INTEGER,
    reporter_user_id INTEGER NOT NULL,
    reason TEXT,
    created_at DATETIME NOT NULL,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (comment_id) REFERENCES comments(id),
    FOREIGN KEY (reporter_user_id) REFERENCES users(id)
);

CREATE INDEX idx_posts_type_created_at ON posts(type, created_at DESC);
CREATE INDEX idx_posts_search_title ON posts(title);
CREATE INDEX idx_comments_post_id_created_at ON comments(post_id, created_at);
CREATE INDEX idx_post_views_daily_date ON post_views_daily(view_date, post_id);
"""


def init_db():
    """Initialize database with schema."""
    if USE_POSTGRES:
        if not DATABASE_URL:
            print("ERROR: DATABASE_URL environment variable not set.")
            return False
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute(POSTGRES_SCHEMA)
        conn.commit()
        cur.close()
        conn.close()
        print("PostgreSQL database schema created.")
    else:
        if os.path.exists('database.sqlite'):
            os.remove('database.sqlite')
            print("Removed existing database.sqlite")
        conn = sqlite3.connect('database.sqlite')
        conn.executescript(SQLITE_SCHEMA)
        conn.commit()
        conn.close()
        print("SQLite database schema created.")
    return True


def seed_data():
    """Insert seed data."""
    now = datetime.now()
    yesterday = now - timedelta(days=1)
    two_days_ago = now - timedelta(days=2)

    # Seed users
    users = [
        ('alice', generate_password_hash('alice123'), 'User-AL01', now),
        ('bob', generate_password_hash('bob123'), 'User-BO02', now),
        ('charlie', generate_password_hash('charlie123'), 'User-CH03', now),
        ('demo', generate_password_hash('demo'), 'User-DEMO', now),
    ]

    # Seed posts
    posts = [
        ('jobs', None, 'Part-time English Tutor Needed',
         'Looking for international students to teach English to Korean children. Flexible hours, 25,000 KRW/hour. Must be fluent in English. Location: Gangnam area.',
         1, 'User-AL01', two_days_ago, 15),
        ('jobs', None, 'Campus Ambassador - Tech Startup',
         'Our startup is looking for international students as campus ambassadors. Great opportunity to build your network.',
         2, 'User-BO02', yesterday, 23),
        ('jobs', None, 'Translation Work (Korean-English)',
         'Need help translating documents from Korean to English. Pay per page, work from home.',
         3, 'User-CH03', now, 8),
        ('culture', None, 'Understanding Korean Drinking Culture',
         "Tips: 1) Always pour for others. 2) Turn away from elders. 3) It's okay to decline politely.",
         1, 'User-AL01', two_days_ago, 45),
        ('culture', None, 'Korean Holiday Guide: Chuseok',
         "Chuseok is coming! Most shops close, trains are packed. Great time to experience Korean culture!",
         2, 'User-BO02', yesterday, 32),
        ('culture', None, 'Navigating Korean Workplace Hierarchy',
         "Tips: Use honorifics, arrive early, participate in team dinners.",
         3, 'User-CH03', now, 12),
        ('academic', None, 'Tips for Korean Language Courses',
         "Practice daily, watch Korean shows, use language exchange apps, don't be afraid to make mistakes!",
         1, 'User-AL01', yesterday, 28),
        ('academic', None, 'How to Prepare for Midterms',
         'Start 2 weeks early, form study groups, visit office hours. Focus on concepts, not memorization.',
         2, 'User-BO02', now, 19),
        ('academic', None, 'Registering for Classes Tips',
         "Have backup courses ready, check if taught in English, ask seniors about teaching styles.",
         3, 'User-CH03', now, 14),
        ('lecture_review', None, 'Introduction to Korean Economy - Prof. Kim',
         "Great course! Lectures in English, professor is patient with international students.",
         1, 'User-AL01', two_days_ago, 35),
        ('lecture_review', None, 'Business Korean - Prof. Lee',
         'Good for formal Korean. Heavy on vocabulary. TAs are helpful.',
         2, 'User-BO02', yesterday, 22),
        ('lecture_review', None, 'Introduction to K-Pop Studies',
         "Fun elective! Lots of video materials. Final project is a group presentation.",
         3, 'User-CH03', now, 41),
        ('free', None, 'Best Budget Food Near Campus',
         "Kimbap Cheonguk, student cafeteria, convenience store lunch boxes. Share your favorites!",
         1, 'User-AL01', yesterday, 52),
        ('free', None, 'SIM Card Recommendations',
         "KT has good coverage. Budget carriers available. Most require ARC for contracts.",
         2, 'User-BO02', now, 18),
        ('free', None, 'Making Korean Friends - My Experience',
         "Join clubs, attend language exchange, be open to new things!",
         3, 'User-CH03', now, 29),
        ('gathering', 'Language_Exchange', 'Korean-English Language Exchange Meetup',
         'Every Saturday 3 PM. 30 min Korean, 30 min English. All levels welcome!',
         1, 'User-AL01', two_days_ago, 38),
        ('gathering', 'Study', 'TOPIK Study Group',
         'Forming study group for TOPIK Level 3-4. Meeting twice a week at library.',
         2, 'User-BO02', yesterday, 15),
        ('gathering', 'Drinking', 'International Student Welcome Party',
         'This Friday at 7 PM! Come meet other international students. First drink on us!',
         3, 'User-CH03', now, 67),
        ('gathering', 'PC_Games', 'League of Legends - Looking for Players',
         'Any LoL players on Korean server? Looking to form a casual team.',
         1, 'User-AL01', now, 24),
    ]

    # Seed comments
    comments = [
        (1, 2, 'User-BO02', "Is this still available? I'm interested!", yesterday),
        (1, 3, 'User-CH03', 'What area exactly in Gangnam?', now),
        (4, 2, 'User-BO02', 'This is so helpful!', yesterday),
        (4, 3, 'User-CH03', 'The turning away thing was hard to remember!', now),
        (7, 3, 'User-CH03', 'Language exchange really helped me!', now),
        (10, 2, 'User-BO02', 'Prof Kim is great!', yesterday),
        (13, 2, 'User-BO02', "Don't forget the tteokbokki place!", now),
        (13, 3, 'User-CH03', 'Student cafeteria breakfast is best value!', now),
        (16, 2, 'User-BO02', "I'll be there Saturday!", now),
        (18, 1, 'User-AL01', 'Count me in! Group chat?', now),
    ]

    today = now.strftime('%Y-%m-%d')
    daily_views = [
        (1, today, 5), (2, today, 12), (3, today, 8),
        (4, today, 20), (5, today, 15), (6, today, 7),
        (7, today, 18), (8, today, 14), (9, today, 9),
        (10, today, 25), (11, today, 11), (12, today, 30),
        (13, today, 35), (14, today, 10), (15, today, 16),
        (16, today, 22), (17, today, 8), (18, today, 45), (19, today, 15),
    ]

    if USE_POSTGRES:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        placeholder = '%s'
    else:
        conn = sqlite3.connect('database.sqlite')
        cur = conn.cursor()
        placeholder = '?'

    # Insert users
    for user in users:
        cur.execute(
            f"INSERT INTO users (username, password_hash, nickname, created_at) VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder})",
            user
        )

    # Insert posts
    for post in posts:
        cur.execute(
            f"INSERT INTO posts (type, theme_tag, title, content, author_user_id, author_nickname_snapshot, created_at, views_total) VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})",
            post
        )

    # Insert comments
    for comment in comments:
        cur.execute(
            f"INSERT INTO comments (post_id, author_user_id, author_nickname_snapshot, content, created_at) VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})",
            comment
        )

    # Update comment counts
    if USE_POSTGRES:
        cur.execute("""
            UPDATE posts SET comments_count = (
                SELECT COUNT(*) FROM comments WHERE comments.post_id = posts.id AND comments.is_deleted = FALSE
            )
        """)
    else:
        cur.execute("""
            UPDATE posts SET comments_count = (
                SELECT COUNT(*) FROM comments WHERE comments.post_id = posts.id AND comments.is_deleted = 0
            )
        """)

    # Insert daily views
    for view in daily_views:
        cur.execute(
            f"INSERT INTO post_views_daily (post_id, view_date, views_count) VALUES ({placeholder}, {placeholder}, {placeholder})",
            view
        )

    conn.commit()
    cur.close()
    conn.close()

    print("Seed data inserted.")
    print("\nDemo accounts:")
    print("  username: demo, password: demo")
    print("  username: alice, password: alice123")
    print("  username: bob, password: bob123")
    print("  username: charlie, password: charlie123")
    return True


if __name__ == '__main__':
    mode = "PostgreSQL" if USE_POSTGRES else "SQLite (local)"
    print(f"Initializing database in {mode} mode...")
    if init_db():
        seed_data()
        print("\nDatabase initialization complete!")
