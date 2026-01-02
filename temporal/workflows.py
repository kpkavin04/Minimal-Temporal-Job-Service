from temporalio import workflow
from temporalio.common import RetryPolicy
from .activities import compute_sum
from datetime import timedelta

class JobStatus:
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@workflow.defn
class JobWorkflow:
    def __init__(self):
        self.status = JobStatus.RUNNING
        self.progress = {"stage": "compute", "attempt": 0}
        self.result = None
        self.error = None

    @workflow.query
    def get_status(self):
        return {
            "status": self.status,
            "progress": self.progress,
            "result": self.result,
            "error": self.error,
        }

    @workflow.run
    async def run(self, args: list[int], fail_first_attempt: bool = False):
        try:
            self.progress = {"stage": "compute", "attempt": self.progress["attempt"] + 1}

            # compute_sum is executed with the dictionary passed in as an argument
            self.result = await workflow.execute_activity(
                compute_sum,
                {"numbers": args[0], "fail_first_attempt": args[1]},
                schedule_to_close_timeout=timedelta(seconds=10),
                start_to_close_timeout=timedelta(seconds=10),
                retry_policy=RetryPolicy(maximum_attempts=2),
            )

            self.status = JobStatus.COMPLETED

        except Exception as e:
            self.status = "FAILED"
            self.error = str(e)
            raise
