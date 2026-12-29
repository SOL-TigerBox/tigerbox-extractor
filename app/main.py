from fastapi import FastAPI

app = FastAPI(title="TigerBox Extractor")


@app.get("/health")
def health() -> dict[str, str]:
    """외부 서비스 호출 없이 API 서버의 기동 상태를 확인한다."""
    return {"status": "ok"}
