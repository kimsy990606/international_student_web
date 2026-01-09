# 국제학생 웹서비스 (Demo v0) PRD

## 1. 목적 (Goal)
국제학생이 한국 대학 생활에서 겪는 정보 비대칭을 줄이기 위해,
- 채용/알바 정보
- 문화 정보
- 학사/강의 관련 정보(팁 중심)
- 모임/번개/언어교환
을 익명(닉네임) 기반으로 공유할 수 있는 무료 웹서비스를 제공한다.

## 2. 범위 (Scope)
### 포함 (In-scope)
- 인증 없는 간편 회원가입/로그인 (username+password만)
- 닉네임 기반 익명 활동(게시글/댓글에 닉네임만 노출)
- 게시판/페이지:
  - Jobs (채용/알바)
  - Culture (문화정보)
  - Academic (학사/시험/수강 팁)
  - Lecture Review (강의 리뷰)
  - Free Board (자유)
  - Gathering (모임/번개/언어교환)
- 검색: 전체 게시글 통합 검색 (제목+내용)
- 조회수 집계: 총 조회수 + 일일 조회수(페이지 카드 하단 Top 1 노출)
- 광고 영역(하단): 데모용 플레이스홀더

### 제외 (Out-of-scope)
- 이메일/휴대폰 인증, 소셜 로그인
- 파일 업로드(특히 시험지/PDF/이미지 업로드)
- 실시간 채팅
- 추천 알고리즘/개인화 피드
- 결제/유료 기능

## 3. 사용자 및 권한
- Guest(비로그인): 게시글 목록/상세 조회, 검색 가능
- Member(로그인): 글 작성/수정/삭제(자기 글), 댓글 작성/삭제(자기 댓글), 신고 가능
- Admin(선택): 신고 처리/삭제/차단 (Demo v0에서는 관리자 UI 없이 DB에서 처리해도 됨)

## 4. 익명성 정책
- 가입 시 nickname 자동 생성: 예) `User-AB12` (중복 방지)
- 서비스 내 노출: nickname만 표시
- 내부 식별: user_id로 작성자/댓글 작성자 연결
- 닉네임 변경: Demo v0에서는 1회 변경 가능 또는 미지원(택1)

## 5. 핵심 문제 & 기능 매핑
- 강의언어/운영이 계획서와 다른 문제 → Lecture Review/Academic 팁 공유
- 강의평 접근 어려움 → Lecture Review 게시판
- 시험 정보 불평등 → Academic에서 "팁/후기/출제경향" 공유
- 문화 이해 부족 → Culture 게시판
- 국제학생 대상 알바/채용 접근 → Jobs 게시판
- 국제학생/한국학생 교류 필요 → Gathering (Language Exchange 태그)

## 6. 기능 요구사항 (Functional Requirements)
### 6.1 회원가입/로그인
- 회원가입 필수 입력: username, password
- username은 unique
- password는 해시 저장 (bcrypt/argon2 권장)
- 로그인 세션 유지 (서버 세션 or secure cookie 세션)

### 6.2 게시글 (Post)
공통 필드:
- type: `jobs | culture | academic | lecture_review | free | gathering`
- title, content, author(nickname 노출)
- created_at, updated_at
- views_total, comments_count

Gathering 전용:
- theme_tag: `Drinking | IRL_Games | PC_Games | Study | Team_Recruitment | Language_Exchange`

기본 기능:
- 목록: type별 목록 페이지 (최신순)
- 상세: 게시글 상세 + 댓글 목록
- 작성: 로그인 필요
- 수정/삭제: 작성자만 가능
- 조회수 증가: 상세 진입 시 증가

### 6.3 댓글 (Comment)
- 작성: 로그인 필요
- 삭제: 작성자만 가능
- 게시글 삭제 시 댓글은 soft delete 처리하거나 함께 숨김

### 6.4 통합 검색
- 경로: `/search?q=...`
- 대상: 전체 posts
- 검색 필드: title + content (LIKE)
- 정렬: 최신순(created_at desc)
- 결과 표시 형식: `[type 라벨] 제목 / 내용 일부(snippet) / 작성일`

### 6.5 MainPage 구성
- Top: 오토플레이 캐러셀 (정보성 posts)
  - 대상: type in (jobs, culture, academic)
  - 기준: 최신 N개 또는 최근 7일 조회수 상위 (Demo는 최신 N개로)
- 검색창: 전체 검색
- Center: 페이지 이동 카드(각 게시판)
  - 카드 하단에 "일일 조회수 Top 1" 노출: 제목/오늘조회수/댓글수
- Bottom: 광고 영역 플레이스홀더

### 6.6 신고(Moderation) - 최소 기능
- 상세 페이지에 "Report" 버튼
- DB에 report 저장 (post_id/comment_id, reporter_user_id, reason, created_at)
- Demo v0에서는 관리자 UI 없어도 됨 (추후 처리)

## 7. 운영/정책 (특히 시험정보)
### “족보” 운영 정책 (Demo v0 필수)
- ✅ 허용: 시험 팁/후기/출제경향/범위/난이도/강의 언어(한국어 진행 여부)/공부법
- ❌ 금지: 시험지/문제 원문 복붙, 사진/스캔/PDF 업로드, 답안 공유, 사전 유출
- UI에 고정 문구로 안내 (Academic, LectureReview, Free 상단 배너 또는 글작성 안내)

## 8. 비기능 요구사항 (Non-functional)
- 보안: 비밀번호 해시, 세션 보안(HTTPOnly, Secure)
- 성능: MVP는 서버 렌더링 + SQLite로 충분
- 로그: 최소 에러 로그
- DB 마이그레이션: 간단히 init.sql 또는 Python init 스크립트

## 9. 기술 스택 (권장 고정)
- Backend: Python Flask
- Templating: Jinja2
- DB: SQLite
- Styling: 간단한 CSS (Bootstrap 사용 가능)

## 10. 성공 기준 (Demo v0 완료 정의)
- 회원가입/로그인 동작
- 6개 타입 게시판 동작
- Gathering 태그 동작
- MainPage 캐러셀 + 검색 + 일일 Top1 노출
- 시험정보 정책 문구 노출 + 파일 업로드 없음
- seed 데이터 포함 (게시글 최소 2~3개씩)
