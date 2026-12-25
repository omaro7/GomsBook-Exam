# Stage 09 — v0.10.0

관리자 PDF 문제집 및 해설집 발행. [설치 및 검증 안내](docs/STAGE-09.md).

## 로컬 기출자료 검토

원본은 `Temp/`에 보관하고 검토 산출물은 `output/audit/`에 둡니다. 두 경로는 Git에서 제외됩니다. 관리자 화면에서 원본과 문항, 이미지, 답안 및 복수정답을 대조한 뒤 승인합니다. 가답안은 확정 전까지 발행에서 제외됩니다.

아래는 이전 단계의 변경 이력과 초기 설치 절차입니다.

# Stage 03-F — v0.4.6

학습 통계 UI 및 브라우저 학습 활동 이력. [설치 및 검증 안내](docs/STAGE-03-F.md).

# Stage 03 — v0.4.0

관리자 AI 해설 및 용어 사전. [설치 및 검증 안내](docs/STAGE-03.md).

# Stage 02-C — v0.3.3

학습용 이미지 분리, 구조화 콘텐츠, 관리자 미리보기 및 검토 승인. [설치 및 검토 가이드](docs/STAGE-02-C.md).

# Stage 02-B — v0.3.2

JSON/ZIP 일괄 등록 및 관리자 이미지 검토, 가답안 확정 이력 추가. [Stage 02-B 설치 및 등록 안내](docs/STAGE-02-B.md).

# Stage 02-A — v0.3.1

2026 A형 가답안 자동 인식 및 관리자 원본 미리보기 추가. [Stage 02-A](docs/STAGE-02-A.md) 참고.

## Stage 02 — v0.3.0

Current instructions: [STAGE-02](docs/STAGE-02.md). Admin menu: 직접 등록 / 일괄 등록 / 추출 및 검토 / 문제은행. Use the Stage 02 upgrade instructions; earlier instructions below are historical.

# GomsBook-Exam / Auditor — Stage 00 v0.1.0

정보시스템 감리사 독립 서비스 초기화 패키지. 기존 프로젝트가 있다면 덮어쓰기 전에 백업하고 비교하십시오.

## Windows 실행

1. Docker Desktop (Linux containers) 및 PowerShell 준비. Docker Compose v2의 `up --wait` 지원 필요.
2. ZIP의 `Auditor` 폴더를 `D:\08.GomsBook-Exam`에 압축 해제.
3. PowerShell에서 다음 명령 실행.

```powershell
Set-Location D:\08.GomsBook-Exam\Auditor
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Auditor.ps1
```

초기 실행은 .env에 임의 비밀번호를 생성하며 기존 .env는 보존합니다. .env는 Git에 커밋하지 마십시오. 포트 변경은 .env의 WEB_PORT로 가능합니다. 기존 MySQL 볼륨의 비밀번호는 .env만 바꿔도 변경되지 않습니다.

- Web: http://localhost:18080/auditor/
- API: http://localhost:18080/auditor/api/v1/health
- Status: http://localhost:18080/auditor/api/v1/system/status
- Swagger: http://localhost:18080/auditor/api/docs

```powershell
.\scripts\Test-Auditor.ps1
docker compose -p gomsbook-auditor ps
docker compose -p gomsbook-auditor logs --tail 100 api worker db web
.\scripts\Stop-Auditor.ps1
```

Stop은 DB 볼륨을 삭제하지 않습니다. `down -v`는 데이터 삭제이므로 일반 종료에는 사용하지 않습니다.

## 범위

React 초기 반응형 상태 화면, FastAPI health/status, MySQL 초기 테이블 2개, Python Worker heartbeat, Nginx 하위 경로 프록시, Docker Compose, JSON 문제 스키마 초안. 문제 추출·등록·AI·학습·인증은 미구현. 실제 시험 문제 미포함.

## 배포

운영 URL 계획: https://exam.goms.co.kr/auditor/ 및 /auditor/api/v1/. 현재 포트는 로컬 loopback에만 노출합니다. 운영 상위 Nginx에서 /auditor/ 경로를 이 서비스로 그대로 전달하는 별도 설정, HTTPS 인증서, 사용자 인증·권한, API 문서 노출 정책, 백업 및 보안 검토가 필요합니다. 실제 운영 서버 배포는 수행하지 않았습니다.

## 다음 Stage

Stage 01 PDF & Excel Extraction. source/pdf와 source/excel의 입력을 읽고 검증된 중간 JSON을 content/questions에 기록하는 기능을 개발합니다. JSON 스키마 초안은 실물 시험지와 정답표를 검토한 후 확정합니다. 복수 정답 배열은 초안이며 선택지 번호와 정답의 정합성은 후속 검증기로 확인합니다.

## 검증 범위

소스 정적 검사만 수행했으며 Docker 데몬 환경이 없어 실제 이미지 빌드·컨테이너 통합 테스트는 미실행입니다. npm/pip 의존성은 범위 지정이며 lockfile 미생성 상태입니다. Windows에서 Start 및 Test 스크립트로 검증해야 합니다. DB 초기화 SQL은 새 볼륨에서만 자동 실행됩니다.


## Stage 00-A — Kubernetes (deployment package v0.1.1)

Docker Compose is unchanged. Optional Docker Desktop kubeadm deployment: see [STAGE-00-A](docs/STAGE-00-A.md). Local Kubernetes uses port 18081 and its own persistent volumes. Application and schema stay at v0.1.0.

## Stage 01 — v0.2.0
PDF/XLSX 추출 및 검토 기능을 추가했습니다. 기존 DB 볼륨 및 Secret 유지. 실행 방법, 지원 포맷과 제한, 테스트: [Stage 01](docs/STAGE-01.md). 기존 Stage 00/00-A 안내는 역사적 기록이며 현재 버전은 0.2.0입니다.

## Stage 01-A (v0.2.1): Admin portal
Problem extraction and manual entry are now administrator-only at `/auditor/admin/`. First start Compose or K8s as above, then provision a local admin via `docker compose -p gomsbook-auditor exec api python -m app.admin_cli create admin` (K8s equivalent in docs). No default credentials. See [STAGE-01-A](docs/STAGE-01-A.md) for login, migration, security, test and deployment instructions. Existing Stage 01 instructions that refer to public extraction are superseded. For HTTPS production set `ADMIN_COOKIE_SECURE=true` in the API runtime.


## Stage 03-A — Learning Home UI/UX v0.4.1
See [STAGE-03-A](docs/STAGE-03-A.md). Frontend UI only; backend version remains 0.4.0.


## Stage 03-B — v0.4.2
Study Mode UI preview: [STAGE-03-B.md](docs/STAGE-03-B.md). Six local demo questions; no production learning API.

## Stage 03-B-1 — v0.4.2.1
Study navigation update: [STAGE-03-B-1.md](docs/STAGE-03-B-1.md).

## Stage 03-B-2 — v0.4.2.2
Separate answer grading and explanation display. See docs/STAGE-03-B-2.md.

## Stage 03-D — v0.4.4
Flashcard UI preview: [STAGE-03-D](docs/STAGE-03-D.md). Backend remains v0.4.0.

## Stage 03-E — v0.4.5
Favorites and Review UI: [STAGE-03-E](docs/STAGE-03-E.md). Local sample records and submitted mock exam outcomes; backend remains v0.4.0.

### Stage 05 — v0.6.0
Actual published DB flashcards replace the 16-card learner preview; admin generation from approved knowledge terms, manual editing, review/publication and archive are supported. See [Stage 04](docs/STAGE-04.md) for migration, setup, publication order and testing limitations. Study and mock exam remain preview data; browser-local records remain unchanged.

### Stage 06 — v0.7.0

See [STAGE-06](docs/STAGE-06.md) for server-side repetition and calendar.

### Stage 07 — v0.8.0
Server-backed mock examinations, immutable snapshots, deadline, resume, scoring, exam history. See [STAGE-07](docs/STAGE-07.md).

### Stage 09 — v0.10.0 (latest)
Stage 08 / v0.9.0 excluded. Admin-only PDF publishing of question book and approved solutions. See [STAGE-09](docs/STAGE-09.md).
