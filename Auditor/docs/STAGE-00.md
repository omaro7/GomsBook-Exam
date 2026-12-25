# Stage 00 개발 기록

- 서비스: web, api, db, worker (4개 컨테이너)
- web에 React 빌드와 Nginx 포함
- health: DB SELECT 1 성공 시 HTTP 200
- worker: 10초 간격 DB heartbeat, 45초 미만이면 정상
- API: `/auditor/api/v1/health`, `/auditor/api/v1/system/status`
- JSON schema: `content/question.schema.json` (초안)
- 완료 기준: Docker Compose 4개 서비스 Healthy, 웹 연결 상태 3개 정상, Swagger 접근, Stop 후 데이터 유지.
- 후속 학습 정책: 공부 모드에서 용어 상세 표시 및 즐겨찾기, 모의고사에서는 채점 이후 용어 해설 표시.
- 캡처 권장: Docker Compose ps, PC/모바일 초기 화면, Swagger, Test 스크립트 PASS 결과. 실제 실행 환경에서 확보할 것.
