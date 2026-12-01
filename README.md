# 클라우드 네이티브 게시판 (기말 프로젝트)

쿠버네티스에 배포한 게시판입니다. 프론트엔드(nginx)와 백엔드(Flask)를 서로 다른 컨테이너 이미지와 Deployment로 배포하고,
GitHub Actions + ArgoCD로 CI/CD를, Prometheus + Grafana로 모니터링을 구성했습니다.

## 구조

```
브라우저(localhost:2000) → VirtualBox 포트포워딩 → Ingress(10.0.2.20) → frontend-service → nginx 파드
                                                                         └ /api/ → backend-service:8001 → Flask 파드 → PostgreSQL(myserver01 10.0.2.3)
```

| 요구사항 | 구현 | 참고 강의 |
|---|---|---|
| 게시판 CRUD | Flask REST API(`/api/posts`) + HTML 한 장 | 11주차 Flask Dockerfile |
| 프론트/백엔드 분리 | `deploy-frontend`(nginx), `deploy-backend`(Flask) 각각 Deployment·Service | 10주차 |
| DB | myserver01 에 직접 설치한 PostgreSQL | 10주차 |
| 외부 접속 | Ingress(ingress-nginx) + MetalLB | 9~10주차 |
| CI/CD | GitHub Actions(이미지 빌드·Docker Hub push) + ArgoCD(자동 Sync) | 11주차 |
| 모니터링 | kube-prometheus-stack(Prometheus·Grafana) | 12주차 |

## 파일

```
backend/    myapp/main.py, requirements.txt, Dockerfile
frontend/   index.html, default.conf, Dockerfile
k8s/        backend/frontend Deployment·Service, Ingress  ← ArgoCD 가 보는 폴더
.github/workflows/ci.yml   main 브랜치 push 시 이미지 2개 빌드·push
```

## 실행 전 준비

- PostgreSQL 이 myserver01(10.0.2.3)에 설치되어 있고, 비밀번호 `mysecretpassword`, 외부 접속이 허용되어 있어야 합니다.
- 게시글 테이블은 미리 만들어 둡니다.
  ```bash
  sudo -u postgres psql -c "CREATE TABLE IF NOT EXISTS posts (id SERIAL PRIMARY KEY, title TEXT, content TEXT);"
  ```
- `k8s/*-deploy.yml` 의 이미지 이름 앞부분은 본인 Docker Hub 아이디입니다.
- GitHub Secrets 에 `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN` 을 등록합니다.
- ArgoCD 앱: Path `k8s`, Namespace `default`, Sync Policy `Automatic`

## 확인 방법

- CRUD: 브라우저 `http://localhost:2000` 에서 작성·수정·삭제
- k8s/DB 상태: `kubectl get deploy,pod,svc,ingress`, `sudo -u postgres psql -c "select * from posts;"`
- CI/CD: `k8s/frontend-deploy.yml` 의 `replicas` 를 2→3 으로 바꿔 커밋 → Actions 실행, ArgoCD 자동 Sync → frontend 파드 3개
- 모니터링: Prometheus `localhost:30090` Status → Targets, Grafana `localhost:2002` 의 `Kubernetes / Compute Resources / Namespace (Pods)` (namespace `default`)

## 제한사항

- 이미지 태그가 `latest` 뿐이라 코드만 바뀌면 ArgoCD 가 변화를 모름 → `kubectl rollout restart deployment deploy-backend deploy-frontend` 로 반영
- DB 접속 정보가 코드에 그대로 있음 (Secret 미사용)
- 입력값 검증, 로그인/권한 없음
- DB 가 myserver01 한 대에만 있음
- 게시글 내용을 HTML 로 그대로 출력해서, 태그가 들어간 글은 화면이 깨질 수 있음
- 서버리스 함수는 구현하지 않음 (선택 항목)
