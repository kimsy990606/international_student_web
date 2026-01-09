#!/usr/bin/env python3
"""Flask application for International Student Web Service."""

import os
import re
import secrets
import string
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, g, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Database configuration
DATABASE_URL = os.environ.get('DATABASE_URL')
USE_POSTGRES = DATABASE_URL and DATABASE_URL.startswith('postgres')

if USE_POSTGRES:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    print("Using PostgreSQL database")
else:
    print("Using SQLite database (local mode)")

# Constants
POST_TYPES = ['jobs', 'culture', 'academic', 'lecture_review', 'free', 'gathering']
THEME_TAGS = ['Drinking', 'IRL_Games', 'PC_Games', 'Study', 'Team_Recruitment', 'Language_Exchange']
TYPE_LABELS = {
    'jobs': 'Jobs',
    'culture': 'Culture',
    'academic': 'Academic',
    'lecture_review': 'Lecture Reviews',
    'free': 'Free Board',
    'gathering': 'Gathering'
}


# Database helpers
def dict_factory(cursor, row):
    """Convert SQLite row to dict."""
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d


def get_db():
    """Get database connection."""
    if 'db' not in g:
        if USE_POSTGRES:
            g.db = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
        else:
            g.db = sqlite3.connect('database.sqlite')
            g.db.row_factory = dict_factory
    return g.db


@app.teardown_appcontext
def close_db(error):
    """Close database connection."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def convert_query(query):
    """Convert PostgreSQL query to SQLite if needed."""
    if USE_POSTGRES:
        return query
    # Convert %s to ? for SQLite
    query = re.sub(r'%s', '?', query)
    # Convert ILIKE to LIKE for SQLite
    query = re.sub(r'ILIKE', 'LIKE', query, flags=re.IGNORECASE)
    # Convert TRUE/FALSE to 1/0 for SQLite
    query = re.sub(r'\bTRUE\b', '1', query, flags=re.IGNORECASE)
    query = re.sub(r'\bFALSE\b', '0', query, flags=re.IGNORECASE)
    # Remove RETURNING clause for SQLite (handled separately)
    query = re.sub(r'\s+RETURNING\s+id', '', query, flags=re.IGNORECASE)
    return query


def query_db(query, args=(), one=False):
    """Query database and return results."""
    db = get_db()
    query = convert_query(query)
    if USE_POSTGRES:
        cur = db.cursor()
        cur.execute(query, args)
        rv = cur.fetchall()
        cur.close()
    else:
        cur = db.execute(query, args)
        rv = cur.fetchall()
        cur.close()
    return (rv[0] if rv else None) if one else rv


def execute_db(query, args=(), returning=False):
    """Execute database query and commit."""
    db = get_db()
    original_query = query
    query = convert_query(query)

    if USE_POSTGRES:
        cur = db.cursor()
        # Re-add RETURNING for PostgreSQL if needed
        if returning and 'RETURNING' not in original_query.upper():
            query = original_query  # Use original with RETURNING
        cur.execute(query, args)
        result = None
        if returning:
            result = cur.fetchone()
        db.commit()
        cur.close()
        return result['id'] if result else None
    else:
        cur = db.execute(query, args)
        db.commit()
        lastrowid = cur.lastrowid
        cur.close()
        return lastrowid if returning else None


# Auth helpers
def generate_nickname():
    """Generate unique nickname like User-AB12."""
    while True:
        suffix = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
        nickname = f'User-{suffix}'
        existing = query_db('SELECT id FROM users WHERE nickname = %s', [nickname], one=True)
        if not existing:
            return nickname


def login_required(f):
    """Decorator for routes that require login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Get current logged in user."""
    if 'user_id' in session:
        return query_db('SELECT * FROM users WHERE id = %s', [session['user_id']], one=True)
    return None


@app.context_processor
def inject_user():
    """Inject current user and constants into templates."""
    return {
        'current_user': get_current_user(),
        'POST_TYPES': POST_TYPES,
        'THEME_TAGS': THEME_TAGS,
        'TYPE_LABELS': TYPE_LABELS
    }


# Routes - Auth
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('Username and password are required.', 'error')
            return render_template('signup.html')

        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'error')
            return render_template('signup.html')

        if len(password) < 4:
            flash('Password must be at least 4 characters.', 'error')
            return render_template('signup.html')

        existing = query_db('SELECT id FROM users WHERE username = %s', [username], one=True)
        if existing:
            flash('Username already exists.', 'error')
            return render_template('signup.html')

        nickname = generate_nickname()
        password_hash = generate_password_hash(password)
        now = datetime.now()

        execute_db(
            'INSERT INTO users (username, password_hash, nickname, created_at) VALUES (%s, %s, %s, %s)',
            [username, password_hash, nickname, now]
        )

        flash(f'Account created! Your nickname is {nickname}. Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        user = query_db('SELECT * FROM users WHERE username = %s', [username], one=True)

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['nickname'] = user['nickname']
            execute_db('UPDATE users SET last_login_at = %s WHERE id = %s', [datetime.now(), user['id']])
            flash('Welcome back!', 'success')
            next_url = request.args.get('next')
            return redirect(next_url or url_for('index'))

        flash('Invalid username or password.', 'error')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """User logout."""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# Routes - Main Page
@app.route('/')
def index():
    """Main page with carousel, search, and page cards."""
    # Carousel: latest 5 posts from jobs/culture/academic
    carousel_posts = query_db('''
        SELECT * FROM posts
        WHERE type IN ('jobs', 'culture', 'academic') AND is_deleted = FALSE
        ORDER BY created_at DESC
        LIMIT 5
    ''')

    # Today's top for each type
    today = datetime.now().strftime('%Y-%m-%d')
    todays_top = {}

    for post_type in POST_TYPES:
        top_post = query_db('''
            SELECT p.*, COALESCE(pv.views_count, 0) as today_views
            FROM posts p
            LEFT JOIN post_views_daily pv ON p.id = pv.post_id AND pv.view_date = %s
            WHERE p.type = %s AND p.is_deleted = FALSE
            ORDER BY today_views DESC, p.created_at DESC
            LIMIT 1
        ''', [today, post_type], one=True)
        todays_top[post_type] = top_post

    return render_template('index.html', carousel_posts=carousel_posts, todays_top=todays_top)


# Routes - Posts
@app.route('/posts')
def post_list():
    """List posts by type."""
    post_type = request.args.get('type', 'free')
    theme = request.args.get('theme')
    page = request.args.get('page', 1, type=int)
    per_page = 20

    if post_type not in POST_TYPES:
        post_type = 'free'

    if post_type == 'gathering' and theme and theme in THEME_TAGS:
        posts = query_db(
            '''SELECT * FROM posts WHERE type = %s AND is_deleted = FALSE AND theme_tag = %s
               ORDER BY created_at DESC LIMIT %s OFFSET %s''',
            [post_type, theme, per_page, (page - 1) * per_page]
        )
        total_result = query_db(
            'SELECT COUNT(*) as cnt FROM posts WHERE type = %s AND is_deleted = FALSE AND theme_tag = %s',
            [post_type, theme], one=True
        )
    else:
        posts = query_db(
            '''SELECT * FROM posts WHERE type = %s AND is_deleted = FALSE
               ORDER BY created_at DESC LIMIT %s OFFSET %s''',
            [post_type, per_page, (page - 1) * per_page]
        )
        total_result = query_db(
            'SELECT COUNT(*) as cnt FROM posts WHERE type = %s AND is_deleted = FALSE',
            [post_type], one=True
        )

    total = total_result['cnt'] if total_result else 0

    return render_template('posts/list.html',
                           posts=posts,
                           post_type=post_type,
                           current_theme=theme,
                           page=page,
                           total=total,
                           per_page=per_page)


@app.route('/posts/<int:post_id>')
def post_detail(post_id):
    """View post detail and increment view count."""
    post = query_db('SELECT * FROM posts WHERE id = %s AND is_deleted = FALSE', [post_id], one=True)

    if not post:
        abort(404)

    # Increment view count (simple version - no duplicate prevention)
    viewed_key = f'viewed_{post_id}'
    if viewed_key not in session:
        execute_db('UPDATE posts SET views_total = views_total + 1 WHERE id = %s', [post_id])

        # Upsert daily view
        today = datetime.now().strftime('%Y-%m-%d')
        existing = query_db(
            'SELECT id FROM post_views_daily WHERE post_id = %s AND view_date = %s',
            [post_id, today], one=True
        )
        if existing:
            execute_db(
                'UPDATE post_views_daily SET views_count = views_count + 1 WHERE post_id = %s AND view_date = %s',
                [post_id, today]
            )
        else:
            execute_db(
                'INSERT INTO post_views_daily (post_id, view_date, views_count) VALUES (%s, %s, 1)',
                [post_id, today]
            )
        session[viewed_key] = True

    # Get comments
    comments = query_db('''
        SELECT * FROM comments
        WHERE post_id = %s AND is_deleted = FALSE
        ORDER BY created_at ASC
    ''', [post_id])

    # Refresh post data after view increment
    post = query_db('SELECT * FROM posts WHERE id = %s', [post_id], one=True)

    return render_template('posts/detail.html', post=post, comments=comments)


@app.route('/posts/new', methods=['GET', 'POST'])
@login_required
def post_create():
    """Create new post."""
    post_type = request.args.get('type', 'free')
    if post_type not in POST_TYPES:
        post_type = 'free'

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        theme_tag = request.form.get('theme_tag')
        post_type = request.form.get('type', post_type)

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('posts/form.html', post_type=post_type, post=None)

        if post_type == 'gathering' and theme_tag not in THEME_TAGS:
            flash('Please select a theme tag for gathering posts.', 'error')
            return render_template('posts/form.html', post_type=post_type, post=None)

        user = get_current_user()
        now = datetime.now()

        post_id = execute_db('''
            INSERT INTO posts (type, theme_tag, title, content, author_user_id, author_nickname_snapshot, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
        ''', [post_type, theme_tag if post_type == 'gathering' else None,
              title, content, user['id'], user['nickname'], now], returning=True)

        flash('Post created successfully!', 'success')
        return redirect(url_for('post_detail', post_id=post_id))

    return render_template('posts/form.html', post_type=post_type, post=None)


@app.route('/posts/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def post_edit(post_id):
    """Edit existing post."""
    post = query_db('SELECT * FROM posts WHERE id = %s AND is_deleted = FALSE', [post_id], one=True)

    if not post:
        abort(404)

    if post['author_user_id'] != session['user_id']:
        abort(403)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        theme_tag = request.form.get('theme_tag')

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('posts/form.html', post_type=post['type'], post=post)

        if post['type'] == 'gathering' and theme_tag not in THEME_TAGS:
            flash('Please select a theme tag for gathering posts.', 'error')
            return render_template('posts/form.html', post_type=post['type'], post=post)

        execute_db('''
            UPDATE posts SET title = %s, content = %s, theme_tag = %s, updated_at = %s
            WHERE id = %s
        ''', [title, content, theme_tag if post['type'] == 'gathering' else None,
              datetime.now(), post_id])

        flash('Post updated successfully!', 'success')
        return redirect(url_for('post_detail', post_id=post_id))

    return render_template('posts/form.html', post_type=post['type'], post=post)


@app.route('/posts/<int:post_id>/delete', methods=['POST'])
@login_required
def post_delete(post_id):
    """Soft delete post."""
    post = query_db('SELECT * FROM posts WHERE id = %s AND is_deleted = FALSE', [post_id], one=True)

    if not post:
        abort(404)

    if post['author_user_id'] != session['user_id']:
        abort(403)

    execute_db('UPDATE posts SET is_deleted = TRUE, deleted_at = %s WHERE id = %s',
               [datetime.now(), post_id])

    flash('Post deleted.', 'info')
    return redirect(url_for('post_list', type=post['type']))


# Routes - Comments
@app.route('/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def comment_create(post_id):
    """Create comment on post."""
    post = query_db('SELECT * FROM posts WHERE id = %s AND is_deleted = FALSE', [post_id], one=True)

    if not post:
        abort(404)

    content = request.form.get('content', '').strip()
    if not content:
        flash('Comment cannot be empty.', 'error')
        return redirect(url_for('post_detail', post_id=post_id))

    user = get_current_user()
    now = datetime.now()

    execute_db('''
        INSERT INTO comments (post_id, author_user_id, author_nickname_snapshot, content, created_at)
        VALUES (%s, %s, %s, %s, %s)
    ''', [post_id, user['id'], user['nickname'], content, now])

    # Update comment count
    execute_db('''
        UPDATE posts SET comments_count = (
            SELECT COUNT(*) FROM comments WHERE post_id = %s AND is_deleted = FALSE
        ) WHERE id = %s
    ''', [post_id, post_id])

    flash('Comment added.', 'success')
    return redirect(url_for('post_detail', post_id=post_id))


@app.route('/comments/<int:comment_id>/delete', methods=['POST'])
@login_required
def comment_delete(comment_id):
    """Soft delete comment."""
    comment = query_db('SELECT * FROM comments WHERE id = %s AND is_deleted = FALSE', [comment_id], one=True)

    if not comment:
        abort(404)

    if comment['author_user_id'] != session['user_id']:
        abort(403)

    execute_db('UPDATE comments SET is_deleted = TRUE, deleted_at = %s WHERE id = %s',
               [datetime.now(), comment_id])

    # Update comment count
    execute_db('''
        UPDATE posts SET comments_count = (
            SELECT COUNT(*) FROM comments WHERE post_id = %s AND is_deleted = FALSE
        ) WHERE id = %s
    ''', [comment['post_id'], comment['post_id']])

    flash('Comment deleted.', 'info')
    return redirect(url_for('post_detail', post_id=comment['post_id']))


# Routes - Search
@app.route('/search')
def search():
    """Search posts by title and content."""
    query_str = request.args.get('q', '').strip()

    if not query_str:
        return render_template('search.html', posts=[], query='')

    # Simple ILIKE search (case-insensitive in PostgreSQL, LIKE in SQLite)
    search_pattern = f'%{query_str}%'
    posts = query_db('''
        SELECT * FROM posts
        WHERE is_deleted = FALSE AND (title ILIKE %s OR content ILIKE %s)
        ORDER BY created_at DESC
        LIMIT 50
    ''', [search_pattern, search_pattern])

    return render_template('search.html', posts=posts, query=query_str)


# Routes - Report
@app.route('/report', methods=['POST'])
@login_required
def report():
    """Create report for post or comment."""
    target_type = request.form.get('target_type')
    post_id = request.form.get('post_id', type=int)
    comment_id = request.form.get('comment_id', type=int)
    reason = request.form.get('reason', '').strip()

    if target_type not in ['post', 'comment']:
        flash('Invalid report target.', 'error')
        return redirect(url_for('index'))

    if target_type == 'post' and not post_id:
        flash('Invalid report target.', 'error')
        return redirect(url_for('index'))

    if target_type == 'comment' and not comment_id:
        flash('Invalid report target.', 'error')
        return redirect(url_for('index'))

    execute_db('''
        INSERT INTO reports (target_type, post_id, comment_id, reporter_user_id, reason, created_at)
        VALUES (%s, %s, %s, %s, %s, %s)
    ''', [target_type, post_id, comment_id, session['user_id'], reason, datetime.now()])

    flash('Report submitted. Thank you for helping keep the community safe.', 'success')

    if post_id:
        return redirect(url_for('post_detail', post_id=post_id))
    return redirect(url_for('index'))


# Error handlers
@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', error='Page not found', code=404), 404


@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', error='Access denied', code=403), 403


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = not USE_POSTGRES  # Debug mode only for local SQLite
    app.run(debug=debug, host='0.0.0.0', port=port)
