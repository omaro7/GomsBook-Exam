# Stage 05. React Learning Platform & API Integration — v0.6.0

## 업데이트
- 기존 `D:\08.GomsBook-Exam\Auditor` 백업. ZIP의 Auditor 폴더를 상위 경로에 덮어쓰기. `.env`, DB volume, PVC/Secret 보존. Compose와 Kubernetes는 별도 DB이며 동일 기기 간 동기화도 동일 서버를 사용할 때만 적용된다.
- 로컬 HTTP에서는 `.env`의 `LEARNER_COOKIE_SECURE=false` (Compose 기본값 false). HTTPS 운영에서는 `LEARNER_COOKIE_SECURE=true`, `ADMIN_COOKIE_SECURE=true` 및 실제 인증서/HTTPS 프록시 필요. Kubernetes의 api.yaml도 운영에서는 두 값을 true로 변경. 운영 배포 전 가입/로그인 IP 속도 제한, 비밀번호 재설정, 운영 백업, 보안 검토 필요.
- `cd D:\08.GomsBook-Exam\Auditor`, ` .\scripts\Start-Auditor.ps1`, `.\scripts\Test-Auditor.ps1`. K8s: `.\scripts\Start-Auditor-K8s.ps1`, 별도 콘솔 `.\scripts\Open-Auditor-K8s.ps1`, `.\scripts\Test-Auditor-K8s.ps1`.
- Compose 학습: http://localhost:18080/auditor/ ; K8s: http://localhost:18081/auditor/ ; 각각 `/admin/`으로 관리자 사이트. 스키마 버전 0.6.0 자동 마이그레이션. 관리자 계정은 학습자 계정과 별도다.

## 콘텐츠 공개
2026 A형 ZIP은 기존 Stage02B 등록 방식. 가답안 상태는 공개 금지; 공식 확정 정답 근거로 검증 및 확정 후 공개. 특수 콘텐츠는 정답 제거 학습 이미지 또는 구조화 콘텐츠 검토 승인 후 공개. 원본 문항을 공개한 다음 해설/용어를 승인하고 카드 초안 생성·공개. 본 단계는 해당 과정을 대신 승인하지 않는다. 공개된 단일 정답 2026 A형만 공부 UI에서 조회. 복수정답 문항은 향후 지원. 기존 수동 문항에서 answer_status가 명시되지 않은 경우 기존 공개 규칙을 적용하고 등록 정답으로 표시한다. 승인 해설이 없으면 빈 상태 표시. 실제 120개 문항의 공개는 공식 정답/학습 콘텐츠 검토 후 가능하다.

## 학습자 기능
가입(영문 소문자/숫자/_.- 4~64자, 비밀번호 12~256자), 로그인, 로그아웃. 별도 PBKDF2 600,000회 해시, 8시간 만료 HttpOnly SameSite strict 쿠키, 커스텀 요청 헤더, 반복 실패 잠금. 학습자 ID는 서버 세션에서 결정. 서버 레코드는 학습자별 최신 문항 정오답/즐겨찾기, 카드 평가/즐겨찾기, 활동 이벤트. 문항 수정 이후 이전 정오답은 누적 진도에서 제외하고 과거 활동은 보존. 가입 시 기존 브라우저 샘플 기록은 자동 이관하지 않으며 삭제하지 않는다.

API base `/auditor/api/v1/learner`: POST `/auth/register`, `/auth/login`, `/auth/logout`; GET `/auth/me`, `/questions?year=2026`, `/questions/{id}/media/{slot}?revision=n`, `/questions/{id}/explanation?revision=n`, `/records`; POST `/questions/{id}/grade` (choice,revision); PUT `/questions/{id}/favorite` (favorite), `/cards/{id}/record` (favorite/rating). 공부 목록에는 정답 및 전체 해설 없음. 승인 전문용어는 풀이 전 제공. 학습 이미지는 검토된 PNG만, 원본 PDF/관리자 이미지 비공개. 채점 후 해설 별도 요청. 현재 공부 API는 시험 엔진이 아니므로 Stage07에서 별도 서버 시험 세션/제출/채점 설계 필요.

## 수동 테스트
1. 관리자 계정과 학습자 계정을 각각 생성하고 권한 분리 확인. 두 학습자 계정에서 학습 기록이 섞이지 않는지 확인.
2. 공개 문제 1개에서 즐겨찾기, 선택지 선택 → 정답 확인 → 해설 확인. 첫/마지막 이동 버튼 숨김 확인. 용어 팝업 확인. 승인된 그림·표·코드·수식 화면 검토.
3. 다른 브라우저에서 동일 계정 로그인하여 정오답/즐겨찾기 및 카드 기록 확인. 다른 계정은 빈 기록이어야 한다. 시험 미리보기는 실제 계정 통계에 포함하지 않는다.
4. 관리자 문항을 수정해 재공개하면 옛 채점 결과가 진도에서 제외되고 즐겨찾기 ID는 유지되는지 확인.
5. 카드 즐겨찾기 및 난이도 평가 → 즐겨찾기/복습/통계 화면 확인.

## 검증 범위 및 제한
Python SQLite 격리 API 테스트, 실제 2026 분석 ZIP 및 학습 이미지 후보 회귀 테스트, MySQL DDL 생성, Node 단위 테스트, TS/TSX transpile 문법 검사. 원본 PDF 재추출, 실제 MySQL, React 전체 빌드 및 브라우저, Docker/K8s 실제 실행은 별도 검증 필요. npm 오프라인 캐시에 KaTeX 타입 패키지가 없었다. 전체 UI는 로그인 후 제공하는 방식으로 변경. 계정에 저장되는 것은 최신 채점/즐겨찾기 및 카드 평가와 서버 활동 기록이며 현재 문제 위치·미채점 답안·열린 해설은 기기 간 동기화되지 않는다. 다른 기기에서는 로그인 또는 새로고침 후 최신 기록을 확인한다. 모의고사는 6문항 샘플 독립 시연이며 결과는 계정 통계에 반영하지 않는다. 목표 점수는 계정별 브라우저 저장. 서버 활동 조회는 최근 5,000건. 반복학습 스케줄 및 운영 시험 데이터, 상세 서버 분석은 후속 Stage. 신규 공개 가입은 개발 환경용이며 상용화 전 별도 운영 보안 점검 필요.
