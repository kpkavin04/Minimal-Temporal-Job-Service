# worker.py
import asyncio
from temporalio.client import Client
from temporalio.worker import Worker
from temporal.workflows import JobWorkflow
from temporal.activities import compute_sum

async def main():
    client = await Client.connect("localhost:7233")

    await Worker(
        client,
        task_queue="jobs-task-queue",  # must match main.py
        workflows=[JobWorkflow],
        activities=[compute_sum],
    ).run()

    print("Worker started...")

if __name__ == "__main__":
    asyncio.run(main())