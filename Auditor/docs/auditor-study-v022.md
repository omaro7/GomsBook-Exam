# 감리 및 사업관리 집중 학습 v0.2.2

## 로컬 실행

프로젝트 루트에서 다음 명령을 실행한다. Python 3과 pypdf가 필요하다.

```powershell
Set-Location Auditor/web
python prepare-study.py
```

생성된 ../../Temp/auditor-study.html을 Chrome에서 직접 열 수 있다.
웹 통합판은 기존 web 의존성이 설치된 환경에서 다음 명령으로 시작한다.

```powershell
npm run dev -- --config vite.study.config.ts
```

터미널에 표시된 /auditor/ 주소에서 감리 및 사업관리 → 이론 · 예상문제를 선택한다.
직접 경로는 /auditor/theory/ 이다. 기출 계정과 API는 기존 개발 환경 설정을 따른다.
일반 빌드에는 교재를 포함하지 않는다. 원본과 생성본은 개인 학습용으로만 관리한다.

## 변경 및 검증

- ../../Temp/GomsBook-Auditor-Study-Codex-Handoff-v0.2.2 아래 원본과 sources를 유지한다.
  생성기는 HTML의 sources와 PDF 이름, SHA-256, 물리 쪽수를 대조한다. 판본이 바뀌면 중단한다.
- 단원 출처를 펼치면 같은 물리 페이지에서 발췌가 시작되는 조문 제목이 나온다.
  같은 페이지의 모든 조문이 해당 단원의 직접 근거라는 뜻은 아니다. 개정 여부와 빠진 별표는 미확인이다.
- 고정 HUD 실측 높이, 즐겨찾기 상태 표시, 첨부 고시와 과거 가이드 구분을 추가했다.
- 기존 lessons의 순서와 각 단원의 q, opts, a, why를 보존한다. 추가 시 끝에 붙이고 버전별 검증 수량을 갱신한다.
  순서 변경 전에는 done, fav, wrong, answers, idx 모두 이전 순번에서 새 순번으로 변환한다.
- goms-auditor-v020은 같은 브라우저와 출처에서 호환된다. file 경로나 웹 포트가 달라지면 자동 공유되지 않는다.
  선택과 해설은 동일 단원 전환 중 유지하며 새로고침 시에는 기존처럼 채점 결과와 진도만 복원한다.
- web에서 node --test tests/*.test.mjs 로 기존 회귀 테스트를 실행한다.
  Chrome과 Node용 playwright가 있으면 생성 후 node tests/theory.cjs 로 독립판을 검증한다.

## v0.3.0 조문 해설 및 실제 API 검증

study_notes.py에 감리기준 본문 25개 조문을 5단원으로 묶고 자체 문제 5개를 추가했다. 기존 42개 순번은 유지한다.
학습 기록은 브라우저에 저장되고 기존 기출 기록과 모의고사는 서버에 저장된다.
theory.css는 기존 대시보드의 남색과 파란색, 강조색, 서체를 따른다.
일반 개발 서버는 로컬 Auditor 웹 127.0.0.1:18080을 통해 API와 기출을 연결한다.

실제 DB 검증은 Auditor/web에서 실행한다. 기존 Docker 이미지와 로컬 기출 DB, Chrome, Node playwright 및 준비된 HTML이 필요하다.
검증용 프로젝트 이름은 auditor-study-check이며 반드시 새 임시 DB에서 시작한다. seed-study.py는 기존 DB에서 2026년 관련 3개 테이블의 행만 읽는다.

```powershell
$env:STUDY_TEST_PASSWORD = [guid]::NewGuid().ToString()
docker compose -p auditor-study-check -f tests/backend-study.yml up -d --wait --pull never
python tests/seed-study.py
node tests/backend-study.cjs
docker compose -p auditor-study-check -f tests/backend-study.yml down
```
