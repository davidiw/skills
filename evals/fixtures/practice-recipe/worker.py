def run(job, current_limit, dispatch):
    if len(job["frames"]) > (current_limit or 3):
        return False
    dispatch(job.get("recipe", "standard"), job["frames"])
    return True
