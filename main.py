from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Simple Starter API")


class SquareRequest(BaseModel):
    number: float


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "FastAPI is running"}


@app.get("/main")
def main_get() -> dict[str, str]:
    return {"message": "GET /main is working"}


@app.post("/main")
def main_post(payload: dict | None = None) -> dict[str, object]:
    return {"message": "POST /main received", "data": payload}


@app.get("/greet/{name}")
def greet_user(name: str, excited: bool = False) -> dict[str, str]:
    greeting = f"Hello, {name}" + ("!" if excited else ".")
    return {"greeting": greeting}


@app.post("/square")
def square_number(payload: SquareRequest) -> dict[str, float]:
    return {
        "input": payload.number,
        "squared": payload.number * payload.number,
    }