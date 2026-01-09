# International Student Hub (Demo v0)

A web service for international students studying in Korea to share information about jobs, culture, academics, and more.

## Features

- **6 Board Types**: Jobs, Culture, Academic, Lecture Reviews, Free Board, Gathering
- **Anonymous Posting**: Users identified by auto-generated nicknames (e.g., User-AB12)
- **Gathering Tags**: Language Exchange, Study Groups, Gaming, Team Recruitment, etc.
- **Daily Top Posts**: Each board shows today's most viewed post
- **Auto-play Carousel**: Featured posts from Jobs/Culture/Academic on main page
- **Search**: Full-text search across all posts
- **Comments & Reports**: Community moderation features

## Tech Stack

- **Backend**: Python Flask + Gunicorn
- **Frontend**: Jinja2 Templates + CSS
- **Database**: PostgreSQL (Supabase)
- **Hosting**: Render

---

## Quick Start (Local Development)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Initialize SQLite database (no Supabase needed for local)
python init_db.py

# 3. Run the app
python app.py

# 4. Open http://localhost:5000
```

---

## Deployment Guide

### Step 1: Set up Supabase Database

1. Go to [Supabase](https://supabase.com) and create a new project
2. Wait for the project to be ready
3. Go to **Project Settings** > **Database** > **Connection string**
4. Copy the **URI** (looks like: `postgresql://postgres:[password]@db.[ref].supabase.co:5432/postgres`)

### Step 2: Initialize Database Schema

```bash
# Set DATABASE_URL temporarily
export DATABASE_URL="postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT].supabase.co:5432/postgres"

# Run init script
python init_db.py
```

### Step 3: Deploy to Render

#### Option A: One-Click Deploy (Recommended)

1. Push your code to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com)
3. Click **New** > **Web Service**
4. Connect your GitHub repository
5. Render will auto-detect `render.yaml`
6. Add environment variable:
   - `DATABASE_URL`: Your Supabase connection string
7. Click **Create Web Service**

#### Option B: Manual Setup

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **New** > **Web Service**
3. Connect GitHub repository
4. Configure:
   - **Name**: `international-student-hub`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Add Environment Variables:
   - `DATABASE_URL`: Your Supabase connection string
   - `SECRET_KEY`: (click Generate)
6. Click **Create Web Service**

---

## Demo Accounts

After running `python init_db.py`:

| Username | Password | Nickname |
|----------|----------|----------|
| demo | demo | User-DEMO |
| alice | alice123 | User-AL01 |
| bob | bob123 | User-BO02 |
| charlie | charlie123 | User-CH03 |

---

## Project Structure

```
international-student-webservice-spec/
├── app.py                 # Flask application
├── init_db.py             # Database initialization
├── requirements.txt       # Python dependencies
├── render.yaml            # Render deployment config
├── Dockerfile             # Docker config (alternative)
├── .env.example           # Environment template
├── .gitignore
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── search.html
│   ├── error.html
│   └── posts/
│       ├── list.html
│       ├── detail.html
│       └── form.html
├── static/
│   └── style.css
└── docs/
    ├── PRD.md
    ├── UI.md
    ├── DB_SCHEMA.md
    └── ROUTES.md
```

---

## Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Main page |
| GET/POST | `/signup` | User registration |
| GET/POST | `/login` | User login |
| GET | `/logout` | User logout |
| GET | `/posts?type=` | List posts by type |
| GET | `/posts/<id>` | View post detail |
| GET/POST | `/posts/new?type=` | Create new post |
| GET/POST | `/posts/<id>/edit` | Edit post |
| POST | `/posts/<id>/delete` | Delete post |
| POST | `/posts/<id>/comments` | Add comment |
| POST | `/comments/<id>/delete` | Delete comment |
| GET | `/search?q=` | Search posts |
| POST | `/report` | Report post/comment |

---

## Content Policy

**Allowed**: Tips, reviews, study advice, exam preparation strategies, course recommendations

**Prohibited**:
- Exam questions or answers (original or copied)
- Scans/photos of exam papers
- PDF uploads of any kind
- Answer keys or solutions

This policy is displayed on Academic, Lecture Reviews, and Free Board pages.

---

## Troubleshooting

### Database Connection Error
- Verify your `DATABASE_URL` is correct
- Check Supabase project is running
- Ensure IP is not blocked in Supabase settings

### Render Deployment Issues
- Check **Logs** tab in Render dashboard
- Verify environment variables are set
- Make sure `gunicorn` is in requirements.txt

### Local Testing
- Use SQLite mode (no DATABASE_URL needed)
- Run `python init_db.py` to create local database

---

## License

Demo project for educational purposes.
