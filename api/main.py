from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import uuid
from temporalio.client import Client
from temporal.workflows import JobWorkflow
from models.schemas import JobRequest, JobResponse

# Global Temporal client
client: Client | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global client
    client = await Client.connect("localhost:7233")
    yield
    if client:
        await client.close()

app = FastAPI(
    title="MemU Minimal Temporal Job Service",
    lifespan=lifespan
)

# API Endpoints
@app.post("/jobs", response_model=JobResponse)
async def create_job(request: JobRequest):
    if client is None:
        raise HTTPException(status_code=500, detail="Temporal client not connected")

    job_id = f"job-{uuid.uuid4().hex[:8]}"
    numbers = request.input.numbers
    fail_first_attempt = request.options.fail_first_attempt

    try:
        await client.start_workflow(
            JobWorkflow,
            (numbers, fail_first_attempt),
            id=job_id,
            task_queue="jobs-task-queue",
        )

        return JobResponse(
            job_id=job_id,
            status="RUNNING",
            progress={"stage": "compute", "attempt": 0},
            result=None,
            error=None,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str):
    if client is None:
        raise HTTPException(status_code=500, detail="Temporal client not connected")

    try:
        workflow_handle = client.get_workflow_handle(job_id)
        status = await workflow_handle.query("get_status")

        return JobResponse(
            job_id=job_id,
            status=status["status"],
            progress=status["progress"],
            result=status["result"],
            error=status["error"],
        )

    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Workflow not found: {str(e)}")
