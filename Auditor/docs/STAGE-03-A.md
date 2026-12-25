# Stage 03-A — Learning Home UI/UX v0.4.1

일반 사용자 홈 UI 변경. API, 관리자 앱, DB 및 Worker는 v0.4.0 유지.

- Desktop: 좌측 사이드바. Mobile: 하단 고정 메뉴 및 native dialog 바텀시트.
- 2026년 A형 원본 PDF 문항 수(25/25/25/25/20)는 정적 안내이며 DB 등록 현황이 아님.
- 실제 학습 기능은 Stage 04~08에서 연결. 클릭 시 기능 안내 표시. 가짜 학습 진행률 없음.
- 관리자 URL은 서비스 안내에서 접근. 인증 및 관리자 앱 소스 변경 없음.
- 기존 상태 확인 API는 유지하며 운영 확인은 기존 Test-Auditor 스크립트 사용.

## 설치
상위 D:\08.GomsBook-Exam에 ZIP 압축 해제(기존 파일 덮어쓰기), 기존 .env/볼륨/PVC 유지.
Docker: scripts/Start-Auditor.ps1, http://localhost:18080/auditor/
K8s: scripts/Start-Auditor-K8s.ps1 및 별도 터미널 scripts/Open-Auditor-K8s.ps1, http://localhost:18081/auditor/
K8s web 이미지 태그만 0.4.1로 변경. API/Worker는 기존 태그 유지.

## 확인
390px, 768px, 1440px에서 메뉴/바텀시트/키보드 접근성 및 관리자 링크 확인. 기존 학습 기능은 미연동.
