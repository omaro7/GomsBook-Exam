# Stage 00-A. Kubernetes Integration — v0.1.1

배포 패키지 v0.1.1. 기존 앱/API/DB 스키마 버전 v0.1.0 유지.

## Windows / Docker Desktop
- Docker Desktop Linux containers, Kubernetes kubeadm 단일 노드, kubectl context `docker-desktop`을 대상으로 한다. 로컬 이미지가 해당 클러스터에서 보여야 한다. kind/외부 클러스터/레지스트리/EKS는 별도 설정 필요.
- Docker Desktop에서 Kubernetes를 활성화하고 기본 StorageClass가 있는지 확인한다 (`kubectl --context docker-desktop get storageclass`).
- Docker Compose와 K8s는 별도 DB와 볼륨을 사용한다. 기존 데이터 자동 이전 없음. Compose는 18080, K8s는 port-forward 18081. 메모리 절약을 위해 한 방식만 실행 권장.
- 기존 프로젝트를 백업하고 ZIP을 병합한다. 기존 `.env`는 덮어쓰지 않는다.

```powershell
cd D:\08.GomsBook-Exam\Auditor
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Auditor-K8s.ps1
# 별도 터미널 (계속 실행)
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Open-Auditor-K8s.ps1
# 추가 터미널
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Test-Auditor-K8s.ps1
```

Web: http://localhost:18081/auditor/; Swagger: /auditor/api/docs.

```powershell
kubectl --context docker-desktop -n gomsbook-auditor get pods,svc,pvc
kubectl --context docker-desktop -n gomsbook-auditor logs deployment/worker --tail=100
kubectl --context docker-desktop -n gomsbook-auditor describe pod db-0
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Stop-Auditor-K8s.ps1
```

## 저장 및 보안
- Secret은 최초 생성 후 유지한다. 기존 PVC와 비밀번호가 불일치하면 복구가 필요하다. Secret은 기본적으로 암호화 저장을 보장하지 않는다. 운영 환경에서는 별도 secret 관리 및 RBAC 적용.
- MySQL 5Gi PVC, Worker source/content/output 각 1Gi PVC. 기본 StorageClass 및 실제 디스크 용량에 의존. Worker source 읽기 전용; PC의 source 폴더 자동 동기화 없음. Stage 01에서 파일 등록/전송 구현 필요.
- 초기 SQL은 새 MySQL 볼륨에서만 수행된다. 후속 스키마 변경은 migration으로 관리한다.
- Stop 스크립트는 replicas=0으로 조정하고 PVC/Secret을 보존한다. namespace 또는 PVC 삭제, Docker Desktop Kubernetes reset은 데이터 손실 가능성이 있다. 백업 필수.
- 로컬 이미지는 `imagePullPolicy: Never`. ErrImageNeverPull이면 Docker Desktop 이미지 스토어/클러스터 설정 확인. 운영 배포에서는 레지스트리와 고유 immutable tag 사용.
- 외부 접근은 지원하지 않는다. localhost port-forward만 사용한다. 운영 TLS/Ingress, NetworkPolicy, HPA, DB 백업 및 복구는 별도 Stage.
- Worker는 아직 heartbeat만 수행한다. 단일 replica 유지.

## 검증
YAML 파싱, 리소스 참조 및 SQL 일치 검사, Python/JSON 검사, ZIP 무결성 검사. 실제 Docker build, PowerShell 실행, K8s API 서버 검증은 미수행.
