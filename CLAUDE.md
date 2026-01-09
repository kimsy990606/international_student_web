# Claude Code / Cursor Agent Rules (MUST FOLLOW)

## Single Source of Truth
- 요구사항 기준 문서: `docs/PRD.md`, `docs/UI.md`, `docs/DB_SCHEMA.md`, `docs/ROUTES.md`
- 모호한 점이 있으면 구현 전에 TODO로 남기고, 임의로 요구사항을 바꾸지 말 것.

## Tech Stack (Fixed)
- Python Flask + Jinja2 + SQLite
- 서버 렌더링 기반
- 최소한의 JS는 캐러셀 자동 슬라이드에만 사용

## Demo Constraints (Hard)
- 회원가입은 username + password만 (이메일/전화/인증 금지)
- 서비스 내 익명: nickname만 노출
- 파일 업로드 기능 만들지 말 것
- 시험문제 원문/스캔/PDF 공유 기능 금지
  - Academic/관련 UI에 “팁/후기만 허용” 안내문 표시

## Implementation Order (Recommended)
1) DB init + seed
2) Auth (signup/login/logout)
3) Posts CRUD (type별)
4) Comments
5) Views (total + daily) + MainPage Today’s Top
6) Search
7) UI polish + 캐러셀 JS + 광고 placeholder

## Deliverables
- 실행 방법이 포함된 `README.md`
- `init_db.py` 또는 `schema.sql` + `seed` 포함
- 기본 seed 데이터(각 타입 최소 2~3개 게시글)
- 프로젝트 구조 예:
  - app.py
  - templates/
  - static/
  - database.sqlite
  - docs/
