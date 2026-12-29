# TigerBox Extractor

컨테이너 운송 오더 추출을 위한 FastAPI 서버입니다. 현재는 서버 기동을 확인하는 API만 제공합니다. DB, API 키, 샘플 문서가 필요하지 않습니다.

## 로컬 실행

Python 3.12와 uv를 사용합니다. 프로젝트 루트에서 실행하세요.
uv가 없다면 먼저 `python -m pip install --user uv`로 설치합니다. Windows에서 uv가 PATH에 없으면 아래 명령의 uv를 `py -3.12 -m uv`로 바꾸세요.

```sh
uv sync --locked
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- [GET /health](http://127.0.0.1:8000/health)는 HTTP 200과 `{"status":"ok"}`를 반환합니다. 외부 서비스 연결은 검사하지 않습니다.
- [Swagger UI](http://127.0.0.1:8000/docs)에서 요청을 직접 실행할 수 있습니다.
- 루트 경로는 등록하지 않아 404가 정상입니다. 종료하려면 Ctrl+C를 누르세요.

## IntelliJ IDEA

1. Python 플러그인을 활성화하고 저장소 루트를 프로젝트로 엽니다.
2. 위의 동기화 명령으로 만든 가상환경을 프로젝트 SDK로 선택합니다. Windows는 `.venv\Scripts\python.exe`, macOS와 Linux는 `.venv/bin/python`입니다.
3. Run → Edit Configurations에서 Python 구성을 추가합니다. 모듈 이름은 `uvicorn`, 매개변수는 `app.main:app --host 127.0.0.1 --port 8000`, 작업 디렉터리는 저장소 루트입니다.
4. 터미널 서버를 종료한 상태에서 Run을 누릅니다. Spring Boot는 8080, 이 서버는 8000을 사용합니다.

## 변경 사항 검증

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
```

`app/main.py`가 진입점이며 `tests/test_health.py`에서 상태 코드와 JSON을 확인합니다.
의존성 변경 시 `pyproject.toml`과 `uv.lock`을 함께 갱신하세요. 가상환경, IDE 설정, 인증 정보, 기업 제공 자료는 커밋하지 않습니다.

## 문서

- [개발 컨벤션](docs/development-conventions.md): 작업 종류, 커밋, PR, 이슈, 네이밍, 보안
- [Git 워크플로](docs/git-workflow.md): 브랜치, 머지 방식, 레포 설정
- [추출 서버 구조](docs/extractor-structure.md): 연동 구조, 패키지 구조, 미정 항목

개발 컨벤션과 Git 워크플로는 `tigerbox-server`와 **같은 내용**으로 둡니다. 한쪽을 고치면 다른 쪽도 같이 고쳐 주세요.
