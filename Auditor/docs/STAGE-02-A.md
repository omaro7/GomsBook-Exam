# Stage 02-A. 2026 Real PDF Verification & Parser Optimization — v0.3.1

## Install / 실행
기존 DB 백업 후 ZIP을 D:\08.GomsBook-Exam 에 풀어 Auditor에 덮어씁니다. `.env`, MySQL Volume, Secret/PVC 유지. `scripts/Start-Auditor.ps1` 또는 `scripts/Start-Auditor-K8s.ps1` 실행 후 관리자 사이트에 로그인합니다. 문제 관리 > 일괄 등록 > 2026 > 원본 A형 PDF 선택 > 추출 요청. 별도 정답표는 필요하지 않습니다. 원본 파일은 이 ZIP에 재배포하지 않습니다. 직접 등록 메뉴도 유지합니다.

## Parser profile
`AUDITOR_2026_A_BOLD`: 표지 제27회(2026년), A형, 25페이지 확인. PDFium 문자 좌표로 좌/우 단과 문항 영역을 분리하며, 선택지 원문 기호의 `FPDFTextObj_GetTextRenderMode` 값 2 (fill-and-stroke)를 가답안으로 읽습니다. 문제 1~120 및 선택지 1~4의 연속성을 확인합니다. 단일 굵은 선택지 미검출/충돌은 정답을 빈 배열로 둡니다. 다른 PDF는 기존 parser 사용. 별도 정답표와 충돌할 경우 기존 충돌 정책 적용. 원본 가답안과 최종 정답은 동일하다고 가정하지 않습니다.

## Review
문항 원본 이미지는 관리자 인증이 필요한 `/v1/extractions/{id}/preview/{number}`에서 조회합니다. PNG는 원본의 Bold 정답을 포함하므로 학습 화면에 노출 금지. 30문항에 시각 검토 표시(포괄적 자동/규칙 기반 표시, 모든 문항을 실제 원본과 대조해야 함). 28번의 그림 선택지는 빈 텍스트이므로 현재 검증에서 승인 차단됩니다. 이미지 선택지의 영속화 및 학습용 표시가 다음 Stage의 필요 기능입니다. 84번은 사설 문자 수식, 118번 ④는 원본에서 생략으로 표기. 누락 정보를 임의 생성하지 않습니다. 검토·승인 후 문제은행 이관은 기존 정책 유지, 최초 비공개. 기존 동일 파일의 등록 작업은 dedup 정책으로 반환되므로 이미 올린 작업이 있다면 자동 재추출되지 않습니다. 기존 검토 데이터를 보존하며 이 버전은 재추출 UI를 추가하지 않았습니다.

## Verification
```
$env:AUDITOR_2026_PDF = 'D:\path\2026-A.pdf'
python -m pip install -r tests/requirements.txt
python -m unittest discover -s tests -v
```
실제 PDF를 지정하여 기존 21개 및 신규 4개 총 25개 PASS. 별도 PyMuPDF 문자 stroke trace 대조에서도 120개 일치 (PyMuPDF는 검증에만 사용, 배포 의존성 아님). `docs/2026-A-verification.json` 가답안 및 SHA-256 확인. 실제 MySQL/Docker/K8s/브라우저 전체 실행 미검증. 원본 문제 텍스트 및 이미지 복원 정확도 100% 의미 아님. 사용자 업로드 파일은 운영 배포 전 보안 검증, 라이선스 및 공개 이용 권한 검토 필요.
