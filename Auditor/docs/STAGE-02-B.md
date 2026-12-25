# Stage 02-B — Question Media & JSON Import Engine v0.3.2

## 설치
기존 프로젝트 백업 후 ZIP의 Auditor 폴더를 D:\08.GomsBook-Exam에 덮어쓴다. .env, DB Volume, K8s Secret/PVC 보존. `scripts\Start-Auditor.ps1` 또는 `scripts\Start-Auditor-K8s.ps1` + `scripts\Open-Auditor-K8s.ps1` 실행. 기존 관리자 계정 유지.

## 2026 A형 일괄 등록
1. 관리자 로그인 → 문제 관리 → 일괄 등록 → ZIP 선택.
2. 별도 제공된 `Auditor-2026-A-Reanalysis.zip`을 업로드. 원본 PDF 대신 재분석 패키지를 선택한다.
3. 검증 완료 후 검토 화면에서 전체 문항 및 정답 확인. 28번 그림 선택지 4개 확인. 원본 대조 체크 후 승인, 문제은행 등록.
4. 문제은행에서 2026년 검색. 이미 동일 연도/문항이 등록되었다면 충돌로 전체 취소된다. 기존 데이터 삭제하지 않는다.
5. 공식 확정 정답 자료 대조 후 필요시 정답 수정 저장 → 근거 입력 → 확정 처리. 이력 저장. 초기 가답안은 공개 차단.

## 규격 및 안전성
- `content/schema/question-v0.3.2.schema.json`: 사용자 지정 10개 필드의 JSON 배열. JSON은 이미지 없는 문항만, ZIP은 루트의 `Auditor-YYYY-A-Questions.json` 또는 `questions.json`과 assets/*.png. 10MiB 업로드, 50MiB 확장, 1000 ZIP 항목, PNG당 4MiB/12MP. 단일 시험연도, 단일 정답, A형 한정. 기존 DB 고유키(year, number)를 유지한다.
- 원본 ZIP은 extraction_job.source_blob에 저장하며 asset metadata, canonical questionId, examType, answerStatus, 원본 페이지는 기존 bank_question.source JSON으로 이관. 별도 테이블 또는 스토리지 변경 없음. 기존 내부 ID YYYY-NNN 보존. schema_metadata 0.3.2.
- `POST /v1/extractions/package`, `GET /v1/extractions/{job_id}/assets/{number}/{index}`, `POST /v1/admin/questions/{id}/final-answer`는 기존 관리자 세션 보호. ZIP을 파일시스템에 풀지 않으며 경로/중복/크기/PNG 유효성 검사. 원본 표시가 포함된 PNG 및 모든 이미지 자산은 관리자 전용. 학습용 이미지 검증 전 이미지 문항 공개 차단. 정답 확정은 관리자 근거 입력에 기반하며 공식 자료 자동 검증은 하지 않는다.
- 기존 PDF/Excel 및 직접 등록 보존. 기존 복수 정답은 내부 배열 구조 유지; 신규 표준 패키지는 단일 정답만. JSON/ZIP import 시 제출자가 FINAL이라고 표시했더라도 관리자의 명시적 검토 전 PROVISIONAL로 저장. 기존 승인 자료가 자동 이관되지는 않는다. 
- 표/코드/수식의 구조적 렌더링 및 정답 표시 없는 학습용 이미지 제작, 개별 이미지 업로드/교체 및 B형 독립 고유키는 후속 작업. 원문 재분석 데이터 자체는 이번 버전에서 수정하지 않았다.

## 검증
`python -m unittest discover -s tests -v` (tests/requirements.txt, API 및 worker 의존성 필요). 실제 PDF/ZIP 회귀 테스트는 `AUDITOR_2026_PDF` 및 `AUDITOR_2026_PACKAGE` 환경변수를 원본 파일 경로로 설정. 이번 검증 28 tests OK (SQLite 격리, 실제 원본 PDF/ZIP). TS transpile 구문 검사 통과. MySQL, npm 전체 타입/빌드, Windows Docker/K8s 실제 실행은 미검증. 테스트 데이터는 통합 소스에 포함하지 않으며 별도 다운로드를 사용한다.
