# 라우트/페이지 설계 (Flask, 서버 렌더링)

## Pages (GET)
- GET `/` : MainPage
- GET `/signup` : 회원가입 폼
- GET `/login` : 로그인 폼
- GET `/logout` : 로그아웃 (POST로 해도 됨)

- GET `/posts` : 게시글 목록
  - query:
    - `type` (필수 권장): jobs/culture/academic/lecture_review/free/gathering
    - `theme` (선택): gathering 전용
    - `page` (선택)

- GET `/posts/<id>` : 게시글 상세 (조회수 증가)
- GET `/posts/new` : 작성 폼
  - query: `type` 필수
- GET `/posts/<id>/edit` : 수정 폼 (작성자만)

- GET `/search` : 통합 검색 결과
  - query: `q` 필수

## Actions (POST)
- POST `/signup` : 회원가입 처리
- POST `/login` : 로그인 처리
- POST `/logout` : 로그아웃 처리 (선택)

- POST `/posts` : 게시글 생성
- POST `/posts/<id>/edit` : 게시글 수정
- POST `/posts/<id>/delete` : 게시글 삭제(soft delete)

- POST `/posts/<id>/comments` : 댓글 생성
- POST `/comments/<id>/delete` : 댓글 삭제(soft delete)

- POST `/report` : 신고 생성
  - body: target_type, post_id/comment_id, reason

## Data rules
- 목록 정렬: created_at DESC
- 검색 정렬: created_at DESC
- MainPage Today’s Top:
  - 각 type별로 post_views_daily(view_date=today) views_count DESC
  - 동률이면 posts.created_at DESC
- 캐러셀:
  - type in (jobs,culture,academic) 최신 5개

## Error handling
- 404: 존재하지 않는 게시글
- 403: 권한 없는 수정/삭제
- flash message 사용: 로그인 필요/성공/실패
