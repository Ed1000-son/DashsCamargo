from fastapi import FastAPI

app = FastAPI(title="Camargo Dash")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}