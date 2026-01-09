# DB 스키마 (SQLite, Demo v0)

## 1) users
- id INTEGER PK AUTOINCREMENT
- username TEXT UNIQUE NOT NULL
- password_hash TEXT NOT NULL
- nickname TEXT UNIQUE NOT NULL
- created_at DATETIME NOT NULL
- last_login_at DATETIME

## 2) posts
- id INTEGER PK AUTOINCREMENT
- type TEXT NOT NULL
  - CHECK(type IN ('jobs','culture','academic','lecture_review','free','gathering'))
- theme_tag TEXT
  - gathering에서만 사용
  - CHECK(theme_tag IN ('Drinking','IRL_Games','PC_Games','Study','Team_Recruitment','Language_Exchange') OR theme_tag IS NULL)
- title TEXT NOT NULL
- content TEXT NOT NULL
- author_user_id INTEGER NOT NULL (FK users.id)
- author_nickname_snapshot TEXT NOT NULL
- created_at DATETIME NOT NULL
- updated_at DATETIME
- views_total INTEGER NOT NULL DEFAULT 0
- comments_count INTEGER NOT NULL DEFAULT 0
- is_deleted INTEGER NOT NULL DEFAULT 0
- deleted_at DATETIME

인덱스 권장:
- idx_posts_type_created_at (type, created_at DESC)
- idx_posts_search_title (title)
- idx_posts_search_content (content)

## 3) comments
- id INTEGER PK AUTOINCREMENT
- post_id INTEGER NOT NULL (FK posts.id)
- author_user_id INTEGER NOT NULL (FK users.id)
- author_nickname_snapshot TEXT NOT NULL
- content TEXT NOT NULL
- created_at DATETIME NOT NULL
- is_deleted INTEGER NOT NULL DEFAULT 0
- deleted_at DATETIME

인덱스:
- idx_comments_post_id_created_at (post_id, created_at)

## 4) post_views_daily (일일 조회수 집계)
- id INTEGER PK AUTOINCREMENT
- post_id INTEGER NOT NULL (FK posts.id)
- view_date DATE NOT NULL  -- 'YYYY-MM-DD'
- views_count INTEGER NOT NULL DEFAULT 0
- UNIQUE(post_id, view_date)

설명:
- 게시글 상세 진입 시:
  - posts.views_total += 1
  - post_views_daily에서 (post_id, 오늘날짜) row upsert 후 views_count += 1

※ Demo v0에서 중복 조회 방지(유저당 1회/일)는 옵션:
- 가장 단순: 그냥 증가
- 조금 개선: 세션에 `viewed_posts_today` set 저장해서 같은 세션에서 재조회는 증가 안 하게

## 5) reports (최소 신고 저장)
- id INTEGER PK AUTOINCREMENT
- target_type TEXT NOT NULL  -- 'post' or 'comment'
- post_id INTEGER
- comment_id INTEGER
- reporter_user_id INTEGER NOT NULL (FK users.id)
- reason TEXT
- created_at DATETIME NOT NULL

CHECK:
- target_type='post'이면 post_id NOT NULL
- target_type='comment'이면 comment_id NOT NULL

## 6) (선택) sessions
Flask 기본 세션을 쓰면 테이블 불필요.
서버 세션을 DB로 관리하려면 별도 구현.
Demo v0에서는 생략 권장.
