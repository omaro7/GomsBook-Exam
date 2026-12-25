# Stage 03-D. Flashcard UI/UX — v0.4.4

기존 Stage 03-C 전체 소스에서 학습 홈의 암기카드 메뉴를 연결했다. 관리자, API, Worker, DB 및 공부 모드/모의고사 엔진은 변경하지 않는다. Web 이미지 태그만 0.4.4로 변경한다.

## 기능
- 2026년 A형 6문항의 기존 샘플 용어 설명을 16개 카드로 변환. 정식 승인 전문용어 DB와 연동되지 않은 UI 미리보기 데이터다.
- 연도 표시, 과목별 선택, 전체/미평가/어려움/즐겨찾기 필터. 세션 시작 시 카드 목록을 고정해 평가 후에도 카드가 갑자기 사라지지 않는다.
- CSS 3D Y축 카드 뒤집기, 키보드 버튼 조작, prefers-reduced-motion 지원.
- 이전/다음 카드 이동 시 앞면 복원; 첫/마지막 경계 버튼 숨김. 난이도 선택과 이동 분리.
- 뒷면 확인 후 어려움/보통/쉬움 평가 가능. 즐겨찾기 및 마지막 평가를 LocalStorage에 기록. 현재 세션 통계와 전체 저장 기록 분리.
- 학습 종료 시 난이도별 집계, 어려운 카드만 다시 학습. 상세 설명 dialog는 모바일 Bottom Sheet.
- 실제 날짜 기반 복습 스케줄링, 사용자 로그인별 동기화, 전체 문항의 카드 생성 및 관리자 카드 등록은 Stage 04 이후 범위.

## 실행
D:\08.GomsBook-Exam 에 ZIP을 풀어 Auditor 소스에 덮어쓰기. 기존 .env, DB 볼륨, Secret, PVC 보존. 기존 Docker 또는 Kubernetes 스크립트 사용.

```powershell
cd D:\08.GomsBook-Exam\Auditor
.\scripts\Start-Auditor.ps1
# 또는
.\scripts\Start-Auditor-K8s.ps1
# 별도 터미널
.\scripts\Open-Auditor-K8s.ps1
```

홈 > 암기카드. Docker localhost:18080/auditor/, Kubernetes localhost:18081/auditor/.

## 검증
Node 22: `cd web; node --experimental-strip-types --test tests/*.test.mjs` (26 tests, 9 신규). TypeScript 엔진 strict 검사 및 TS/TSX 구문 검사. React 전체 타입 검사/빌드, 실제 브라우저의 3D 렌더링, Docker/Kubernetes 런타임 검증은 미수행. 로컬 저장은 현재 브라우저/Origin 한정이며 세션 위치는 새로고침 후 복원하지 않는다. 단일 연도 미리보기이며 실제 등록된 카드 수와 무관하다.
