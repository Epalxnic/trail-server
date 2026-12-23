from fastapi import FastAPI

app = FastAPI(
    title="Trail Server",
    description="Сервер для приложения-путеводителя по пешим маршрутам",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Trail Server работает"
    }


@app.get("/health")
def health_check():
    return {"healthy": True}