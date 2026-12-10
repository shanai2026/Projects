from enum import Enum
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="Calculator API (GET & POST)")


class Operation(str, Enum):
    add = "add"
    subtract = "subtract"
    multiply = "multiply"
    divide = "divide"


class CalculationRequest(BaseModel):
    a: float 
    b: float
    operation: Operation


class CalculationResponse(BaseModel):
    a: float
    b: float
    operation: Operation
    result: float


def compute(a: float, b: float, operation: Operation) -> float:
    if operation == Operation.add:
        return a + b
    if operation == Operation.subtract:
        return a - b
    if operation == Operation.multiply:
        return a * b
    if operation == Operation.divide:
        if b == 0:
            raise HTTPException(status_code=400, detail="Cannot divide by zero.")
        return a / b
    raise HTTPException(status_code=400, detail="Unsupported operation.")


@app.get("/calculate", response_model=CalculationResponse)
def calculate_get(
    a: float = Query(..., description="First number"),
    b: float = Query(..., description="Second number"),
    operation: Operation = Query(..., description="Operation: add, subtract, multiply, divide"),
) -> CalculationResponse:
    result = compute(a, b, operation)
    return CalculationResponse(a=a, b=b, operation=operation, result=result)


@app.post("/calculate", response_model=CalculationResponse)
def calculate_post(req: CalculationRequest) -> CalculationResponse:
    result = compute(req.a, req.b, req.operation)
    return CalculationResponse(
        a=req.a,
        b=req.b,
        operation=req.operation,
        result=result,
    )