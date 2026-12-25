"""Decorators that watch other functions."""

from functools import wraps


def counted(func):
    """Count the calls of func in wrapper.calls."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        """Count, then call."""
        wrapper.calls += 1
        return func(*args, **kwargs)

    wrapper.calls = 0
    return wrapper


def logged(log, tag):
    """Return a decorator that records every result in log."""

    def decorate(func):
        """Wrap func."""

        @wraps(func)
        def wrapper(*args, **kwargs):
            """Call, record, return."""
            result = func(*args, **kwargs)
            log.append(f"{tag} {result}")
            return result

        return wrapper

    return decorate


def retry(times):
    """Return a decorator that tries up to times times."""

    def decorate(func):
        """Wrap func."""

        @wraps(func)
        def wrapper(*args, **kwargs):
            """Try again after a ValueError."""
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ValueError:
                    if attempt == times:
                        raise

        return wrapper

    return decorate


def flaky_run(failures, times):
    """Run a part that fails a number of times before it works."""
    log = []

    @retry(times)
    @logged(log, "PART")
    def start():
        """Fail until the failures are used up."""
        nonlocal failures
        if failures > 0:
            failures -= 1
            log.append("JAM")
            raise ValueError("jam")
        return "OK"

    try:
        start()
    except ValueError:
        log.append("FAILED")
    return log
