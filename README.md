# Minimal Temporal Job Service
A FastAPI service integrated with Temporal for reliable job execution with automatic retries.

## Prerequisites
- Python 3.10+
- Docker and Docker Compose
- pip

## Project Structure
```
.
├── api/
│   └── main.py           # FastAPI server
├── docker-compose/
├── models/
│   └── schemas.py        # Pydantic models
├── temporal/
│   ├── activities.py     # Activity implementation
│   ├── worker.py         # Temporal worker
│   └── workflows.py      # Temporal workflow definitions
├── requirements.txt      # Project requirements
└── README.md
```

## 1. Starting Temporal Server

### Using Docker Compose

```bash
# Clone Temporal's docker-compose setup
git clone https://github.com/temporalio/docker-compose.git 
cd temporal-docker

# Start Temporal server
docker-compose up -d

# Verify it's running 
docker ps
```
## 2. Starting the Worker and API

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Terminal 1: Start the Temporal Worker

```bash
python -m temporal.worker
```

You should see output indicating the worker is polling the task queue:
```
Worker started...
```

### Terminal 2: Start the FastAPI Server

```bash
uvicorn api.main:app --reload
```
## 3. Verifying Core Requirements

### 1. Start a Job (POST /jobs)

```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "input": {"numbers": [1, 2, 3, 4]},
    "options": {"fail_first_attempt": true}
  }'
```

**Expected Response:**
```json
{
  "job_id": "{job_id}",
  "status": "RUNNING",
  "progress": {"stage": "compute", "attempt": 0},
  "result": null,
  "error": null
}
```

### 2. Query Job Status (GET /jobs/{job_id})

```bash
# Replace {job_id} with the job_id from the previous response
curl http://localhost:8000/jobs/{job_id}
```

**Expected Response:**
```json
{
  "job_id": "{job_id}",
  "status": "COMPLETED",
  "progress": {"stage": "compute", "attempt": 1},
  "result": 10,
  "error": null
}
```

### 3. Controlled Failure + Automatic Retry

**Evidence in Worker Logs:**

When `fail_first_attempt: true`, you should see in the worker terminal:

```
Completing activity as failed ({'activity_id': '1', 'activity_type': 'compute_sum', 'attempt': 1, 'namespace': 'default', 'task_queue': 'jobs-task-queue', 'workflow_id': 'job-6268b958', 'workflow_run_id': '019b7d05-aa57-74d4-a348-8dac01b7cb69', 'workflow_type': 'JobWorkflow'})
```

**Retry Policy Configuration** (in `workflows.py`):
- `maximum_attempts=2`
- `schedule_to_close_timeout=10s`
- `start_to_close_timeout=10s`



### 4. Test without failure:
```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "input": {"numbers": [5, 10, 15]},
    "options": {"fail_first_attempt": false}
  }'
```

### 5. Query Job Status (GET /jobs/{job_id})

```bash
# Replace {job_id} with the job_id from the previous response
curl http://localhost:8000/jobs/{job_id}
```

**Expected Response:**
```json
{
  "job_id": "{job_id}",
  "status": "COMPLETED",
  "progress": {"stage": "compute", "attempt": 1},
  "result": 30,
  "error": null
}
```

Result should be `30` immediately without retry.

## 4. Key Design Decisions

### Architecture

- **Separation of Concerns**: FastAPI handles HTTP and Temporal handles durable execution
- **Single Dictionary Pattern**: Activities receive a single dictionary argument for cleaner serialization
- **Type Safety**: Pydantic models ensure request/response validation

### Workflow Design

- **Query Pattern**: Status exposed via `@workflow.query` for real-time progress tracking without side effects
- **State Management**: Workflow instance variables (`self.status`, `self.progress`) track execution state
- **Error Handling**: Exceptions properly propagate while updating workflow state

### Activity Retry Logic

- **Attempt Tracking**: Uses `activity.info().attempt` (Temporal's built-in counter) to determine current attempt number
- **Controlled Failure**: Only fails on first attempt (`attempt == 1`)
- **Automatic Retry**: Temporal's retry policy handles subsequent attempts without manual intervention

### API Design

- **RESTful**: POST for creation, GET for status retrieval
- **Job ID Generation**: UUID-based IDs ensure uniqueness

## 5. AI Usage Disclosure

**AI Tools Used:** ChatGPT for:
- Initial project scaffolding and file structure
- Temporal SDK API reference and best practices
