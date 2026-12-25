# Stage 01. PDF & Excel Extraction — v0.2.0

## 설치 / 업그레이드
기존 Auditor 디렉터리에 ZIP의 Auditor 내용 덮어쓰기. 먼저 DB 백업 권장. 기존 `.env`, Docker volume, K8s Secret/PVC를 삭제하지 않는다. Compose 및 K8s는 각각 다른 DB를 사용한다. FastAPI 기동 시 `extraction_job` 테이블을 멱등 생성한 뒤 schema_metadata를 0.2.0으로 업데이트한다. 기존 Stage 00 초기 SQL은 그대로 유지한다. K8s DB probe는 0.1.0 및 0.2.0 모두 허용한다.

Compose: `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Auditor.ps1` → http://localhost:18080/auditor/

K8s: `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Auditor-K8s.ps1` → 별도 터미널에서 `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Open-Auditor-K8s.ps1` → http://localhost:18081/auditor/ (Docker Desktop kubeadm 기준).

## 사용법
1. 웹의 기출문제 추출 관리에서 연도, PDF/XLSX, 선택적 정답표를 등록한다.
2. 작업은 QUEUED → RUNNING → REVIEW_REQUIRED로 전이된다. 실패는 FAILED; 재시도 가능. 추출 완료는 API 폴링으로 감지하며 고정 렌더 대기는 없다. Worker는 2초 간격으로 큐 확인; 파싱 제한 120초; 장애로 중단된 작업은 10분 후 FAILED 전환.
3. 원본 다운로드 후 문항과 정답을 대조한다. 이전/다음 또는 셀렉트로 이동한다. 문제번호, 과목, 본문, 선택지, 정답 수정 및 문항 추가/삭제 가능.
4. 검토 저장 및 검증 → 원본 대조 확인 체크 → 최종 승인. 오류가 남거나 원본 확인하지 않으면 승인 불가. 누락 의심 번호 및 이미지/스캔 경고는 원본 대조 필요. 승인 데이터는 잠금 처리된다.
5. 승인 JSON 다운로드. Stage 02 문제은행 등록은 아직 하지 않는다.

## 지원 포맷
- 파일 각각 최대 10 MiB, PDF 최대 250p, XLSX 최대 30개 시트/시트당 10000 데이터행/100열, 작업당 2000문항 및 결과 5 MiB.
- PDF: 텍스트 레이어 기반, 줄 시작 `1. 문제`, 선택지는 `①` 또는 `(1)` 형식, 같은 줄 선택지도 분리. `정답: 2`는 현재 문항에 할당. 별도 PDF 정답표는 `1: 2`, `1. ②` 형식. 복수 정답 쉼표/슬래시. 실제 감리사 원본의 다단 편집, 표, 그림, 글꼴 인코딩, 반복 헤더/푸터에는 별도 튜닝 필요. 이미지가 감지되면 경고만 표시하고 원본에서 확인; OCR 및 도형/표 이미지 자동 추출은 미구현.
- XLSX: 첫 행 헤더 `문제번호 | 과목 | 문제 | 선택지1 | 선택지2 | 선택지3 | 선택지4 | 정답` (영어 number/subject/question/choice1.../answer도 가능). 정답만 있는 시트는 번호/정답 헤더. XLS/CSV 미지원. 수식은 저장된 캐시값만 읽으며 계산하지 않음. 빈 캐시, 병합셀, 비정형 시트는 수동 보완.
- 동일 연도/원본 바이트/정답표 바이트 조합은 동일 작업 반환. 다른 파일 간 중복 문항 통합은 Stage 02. 전체 문항 수/마지막 번호는 원본 대조로 확인. 단일 번호 체계 가정.
- 원본과 결과는 MySQL 저장 (두 런타임 각각 별도), 파일 공유 PVC 의존 없음. DB 백업에 원본 포함. 작업 목록 최근 100건. `source/` 폴더는 기존 호환용이며 자동 감시는 하지 않음.

## API
기준 `/auditor/api/v1/extractions`:
- POST multipart `year`, `file`, optional `answer_file`
- GET 목록, GET `/{id}` 상세/오류
- GET `/{id}/source` (정답표: `?answer=true`)
- PUT `/{id}/review` JSON `{revision,questions}` (낙관적 버전 확인)
- POST `/{id}/approve` JSON `{revision,confirm_source:true}`
- POST `/{id}/retry`, GET `/{id}/export`

## 검증
`tests/fixtures`의 PDF/XLSX는 합성 시험 데이터이며 실제 기출문제가 아니다. 웹에서 sample-questions.pdf + sample-answers.pdf 등록 시 2문항, XLSX 등록 시 2문항 예상. 승인 JSON 다운로드 검증. API는 로컬 개발용으로만 사용(인증/권한/파일 검사/사용량 제한/보안 강화는 상용 단계에서 추가). 업로드된 신뢰할 수 없는 문서는 공개 서비스에서 처리하지 않는다.

로컬 Python 테스트: 가상환경에서 `pip install -r api/requirements.txt -r worker/requirements.txt reportlab` 후 `python tests/test_extraction.py -v`. DB 엔진은 테스트에서 스텁 처리하며 실제 MySQL/K8s 테스트는 아니다.

## 출판용 캡처 지시
01. 기출문제 추출 관리 빈 화면 / 02. 파일 선택 후 QUEUED 또는 RUNNING / 03. REVIEW_REQUIRED 결과와 문항 편집 / 04. 정답 누락·중복 검증 경고 / 05. 원본 대조 후 APPROVED 및 JSON / 06. Compose ps / 07. kubectl get pods,svc,pvc. 실제 Windows 실행 후 캡처한다.
