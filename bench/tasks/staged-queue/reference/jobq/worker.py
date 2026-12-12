def run_once(store, handlers, now, lease=60):
    job = store.claim(now, lease)
    if job is None:
        return False
    handler = handlers.get(job["kind"])
    if handler is None:
        store.fail(job["id"], job["token"], f"no handler: {job['kind']}", now)
        return True
    try:
        handler(job["payload"])
    except Exception as e:
        store.fail(job["id"], job["token"], f"{type(e).__name__}: {e}", now)
    else:
        store.finish(job["id"], job["token"], now)
    return True
