from fastapi import FastAPI

app = FastAPI(title="Pathwise")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}