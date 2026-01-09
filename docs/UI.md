# UI 스펙 (Demo v0)

## 공통 레이아웃
- 상단 네비:
  - 로고(메인 이동)
  - 메뉴: Gathering / Free / Lecture Reviews / Jobs / Culture / Academic
  - 로그인 상태: Nickname 표시 + Logout
  - 비로그인: Login / Sign up
- 본문 컨테이너
- 푸터(광고/약관 링크 자리)

---

## 1) MainPage `/`
### A. Top 영역
1) 오토플레이 캐러셀 (Banner Carousel)
- 한 번에 1개 카드 노출
- 자동 슬라이드: 4~6초 간격 (프론트 JS)
- 좌/우 버튼 + 도트 인디케이터(선택)
- 데이터: 정보성 posts (jobs/culture/academic) 최신 5개
- 카드 구성:
  - [type 라벨] 제목
  - 내용 1~2줄 요약
  - 클릭 시 상세로 이동

2) 통합 검색창
- 입력: 키워드
- 제출: `/search?q=...`
- placeholder: "Search all posts..."

### B. Center 영역 (페이지 카드)
- 카드 목록 (6개)
  - Gathering, Free Board, Lecture Reviews, Jobs, Culture, Academic
- 카드 클릭 시 해당 목록 페이지로 이동
- 카드 하단: “Today’s Top”
  - 제목(클릭 가능)
  - 오늘조회수
  - 댓글수

### C. Bottom 영역
- 광고 영역(placeholder)
  - 텍스트 또는 이미지 배너 1개
  - 추후 확장 가능

---

## 2) List Page (공통 목록) `/posts?type=...`
- 상단: 페이지 제목 + (gathering이면 태그 필터 드롭다운/칩)
- 정렬: 최신순 기본
- 게시글 리스트 아이템:
  - (gathering) `theme_tag / title / content snippet`
  - (others) `title / content snippet`
  - 우측 또는 하단에 created_at, views_total, comment_count (간단히)

- “Write” 버튼: 로그인 상태에서만 활성

---

## 3) Post Detail `/posts/<id>`
- 상단: 제목 + 메타(작성자 nickname, 작성일, 조회수)
- 본문: content
- (gathering) theme_tag 강조 표시
- 버튼:
  - 작성자면 Edit/Delete
  - 로그인 상태면 Report
- 댓글 섹션:
  - 댓글 목록 (nickname + 시간 + 내용)
  - 댓글 작성 폼 (로그인 필요)

---

## 4) Write/Edit `/posts/new?type=...`, `/posts/<id>/edit`
- 공통 입력: title, content
- gathering이면 theme_tag 선택 필수
- 상단에 정책 배너(특히 Academic/Lecture/Free):
  - “시험문제 원문/파일 공유 금지, 팁/후기만 허용”

---

## 5) Search Result `/search?q=...`
- 상단: 검색어 표시
- 결과 리스트:
  - `[type 라벨] title`
  - snippet
  - created_at
- 정렬: 최신순
- 클릭 시 상세 이동
