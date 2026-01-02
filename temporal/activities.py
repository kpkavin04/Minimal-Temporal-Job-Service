from temporalio import activity

@activity.defn
async def compute_sum(args: dict):
    numbers = args["numbers"]
    fail_first_attempt = args.get("fail_first_attempt", False)

    info = activity.info()
    current_attempt = info.attempt

    # Simulate first attempt failure
    if fail_first_attempt and current_attempt == 1:
        raise Exception("First attempt failed")
    
    int_numbers = [int(n) for n in numbers]
    
    return sum(int_numbers)