# Extractor Structure

> 이 문서는 `tigerbox-extractor` 전용이다. `tigerbox-server`는 `backend-structure.md`를 둔다.
> [development-conventions.md](development-conventions.md)와 [git-workflow.md](git-workflow.md)는 두 레포에 같은 내용으로 두지만, 이 문서는 레포마다 내용이 다르다.

## 1. 프로젝트 개요

TigerBox는 컨테이너 운송 오더를 한 곳에서 받아 검수·등록·회신하는 통합 인박스다.
신한 스퀘어브릿지 해커톤 4기 × 호랑이얼굴 과제로 앱SOL루트 팀이 개발한다.

이 레포는 원본 파일(메일, 엑셀, PDF)에서 오더 정보를 추출하는 FastAPI 서버다.

### 연동 방향

```txt
tigerbox-web  ──(REST)──>  tigerbox-server  ──(REST)──>  tigerbox-extractor
                                  │
                                  └──(JDBC)──>  PostgreSQL
```

- `tigerbox-server`만 이 서버를 호출한다. 프론트는 직접 호출하지 않는다.
- 추출 결과를 응답으로 돌려주고, 오더 저장은 `tigerbox-server`가 한다. 이 서버는 DB를 쓰지 않는다.
- 외부 연동 호출에는 반드시 타임아웃을 설정한다.

## 2. 패키지 구조

```txt
tigerbox-extractor
├── app/
│   └── main.py              # FastAPI 진입점, GET /health
└── tests/
    └── test_health.py
```

> **미정 — 첫 추출 기능 PR에서 확정한다.**
>
> - 채널별 파싱, AI 추출, 정규화, 검증 코드를 나누는 방식과 위치
> - 요청·응답 모델의 위치와 네이밍

## 3. API 계약과 추출 규칙

현재 API는 서버 기동을 확인하는 `GET /health`뿐이다. 외부 서비스 연결은 검사하지 않는다.

> **미정 — `tigerbox-server`와 합의한 뒤 확정한다.**
>
> - 추출 요청 방식 (파일 전달 방법, 동기·비동기, 타임아웃)
> - 추출 응답 필드와 오류 응답 형식
> - 추출 신뢰도 표현 방식
> - 추출값 정규화와 검증을 두 서버가 나눠 맡는 범위

JSON 필드는 [development-conventions.md의 Code Naming Convention](development-conventions.md#7-code-naming-convention)에 따라 camelCase를 쓴다.

## 4. 로컬 실행

절차와 명령은 [README](../README.md)에 있다. 구조상 알아둘 점만 여기 적는다.

- **Python 3.12.** `.python-version`과 `pyproject.toml`에 고정되어 있다.
- **패키지 관리자는 uv.** `uv.lock`을 커밋하고 `uv sync --locked`로 설치한다.
- **포트는 8000.** `tigerbox-server`가 8080을 쓴다.

## 5. 문서 구조

```txt
tigerbox-extractor
├── .github/
│   ├── pull_request_template.md
│   ├── ISSUE_TEMPLATE/issue.yml
│   └── workflows/ci.yml              # 미작성
├── docs/
│   ├── development-conventions.md    # 작업 종류, 커밋, PR, 이슈 (두 레포 같은 내용)
│   ├── git-workflow.md               # 브랜치, 머지, Flyway, 레포 설정 (두 레포 같은 내용)
│   └── extractor-structure.md        # 이 문서 (레포마다 다름)
├── AGENTS.md                         # AI 코딩 도구용 안내 (어떤 문서를 언제 읽을지)
├── CLAUDE.md                         # AGENTS.md를 가리키는 한 줄
└── README.md                         # 소개, 로컬 실행, 검사 명령, 문서 링크
```

- PR·이슈 템플릿, `development-conventions.md`, `git-workflow.md`는 두 백엔드 레포에 **같은 내용**으로 둔다. 한쪽을 고치면 다른 쪽도 같이 고친다.
- `ci.yml`, `AGENTS.md`, `*-structure.md`, `README.md`는 레포마다 내용이 다르다.
