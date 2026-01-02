from pydantic import BaseModel
from typing import List, Dict, Any


class JobInput(BaseModel):
    numbers: List[int]


class JobOptions(BaseModel):
    fail_first_attempt: bool = False


class JobRequest(BaseModel):
    input: JobInput
    options: JobOptions


class JobResponse(BaseModel):
    job_id: str
    status: str
    progress: Dict[str, Any]
    result: int | None
    error: str | None
