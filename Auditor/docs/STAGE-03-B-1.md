# Stage 03-B-1 — Study Navigation v0.4.2.1
- 이전문제 / 정답 및 해설 확인 / 다음문제 순서로 하단 버튼 배치.
- 첫 문항 이전 버튼 미렌더링, 끝 문항 다음 버튼 미렌더링. 단일 문항은 중앙 버튼만 렌더링.
- 채점 없이 이동 가능. 이번 세션의 미채점 선택과 채점 결과를 문항별로 복원. 기존 LocalStorage 기록 정책 유지.
- 채점 후 중앙 버튼은 해설로 이동. 마지막 문항의 학습 종료 및 결과 보기는 별도 버튼.
- 필터가 적용된 세션 내 위치로 경계 판정. 기존 6문항 미리보기 및 관리자/API/DB 유지.
- Docker/K8s 실행은 기존 스크립트 사용. 프론트엔드 버전만 변경.
- 테스트: `node --experimental-strip-types --test web/tests/study-navigation.test.mjs` (Node 22).
