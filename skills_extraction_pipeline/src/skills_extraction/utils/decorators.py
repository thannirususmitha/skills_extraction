"""
Decorators
==========

Useful decorators for timing, retrying, and caching.

Usage:
    >>> from skills_extraction.utils.decorators import timer, retry
    >>>
    >>> @timer
    ... def slow_function():
    ...     time.sleep(1)
    ...
    >>> @retry(max_attempts=3)
    ... def flaky_function():
    ...     pass
"""

import functools
import time
from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

from skills_extraction.utils.logger import get_logger

P = ParamSpec("P")
T = TypeVar("T")


def timer(func: Callable[P, T]) -> Callable[P, T]:
    """Decorator to measure and log function execution time.

    Args:
        func: Function to decorate.

    Returns:
        Decorated function that logs execution time.

    Example:
        >>> @timer
        ... def process_data(data):
        ...     # processing...
        ...     return result
        >>>
        >>> process_data(my_data)
        # Logs: "Function 'process_data' took 2.34 seconds"
    """
    logger = get_logger(func.__module__)

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        start_time = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            elapsed = time.perf_counter() - start_time
            logger.debug(
                f"Function '{func.__name__}' completed",
                elapsed_seconds=round(elapsed, 3),
            )
            return result
        except Exception as e:
            elapsed = time.perf_counter() - start_time
            logger.error(
                f"Function '{func.__name__}' failed",
                elapsed_seconds=round(elapsed, 3),
                error=str(e),
            )
            raise

    return wrapper


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Decorator to retry a function on failure with exponential backoff.

    Args:
        max_attempts: Maximum number of retry attempts.
        delay: Initial delay between retries in seconds.
        backoff: Multiplier for delay after each retry.
        exceptions: Tuple of exception types to catch and retry.

    Returns:
        Decorator function.

    Example:
        >>> @retry(max_attempts=3, delay=1.0)
        ... def flaky_api_call():
        ...     # might fail sometimes
        ...     pass
    """
    logger = get_logger(__name__)

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            current_delay = delay
            last_exception: Exception | None = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts:
                        logger.warning(
                            f"Retry attempt {attempt}/{max_attempts} for '{func.__name__}'",
                            error=str(e),
                            next_delay=current_delay,
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"All {max_attempts} attempts failed for '{func.__name__}'",
                            error=str(e),
                        )

            # This should never be reached, but satisfies type checker
            if last_exception:
                raise last_exception
            raise RuntimeError("Unexpected error in retry decorator")

        return wrapper

    return decorator


def validate_input(
    *validators: Callable[..., bool],
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Decorator to validate function inputs before execution.

    Args:
        *validators: Validator functions that take the same args as the decorated function.

    Returns:
        Decorator function.

    Example:
        >>> def is_non_empty(text: str) -> bool:
        ...     return bool(text and text.strip())
        >>>
        >>> @validate_input(is_non_empty)
        ... def process_text(text: str) -> str:
        ...     return text.upper()
    """

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            for validator in validators:
                if not validator(*args, **kwargs):
                    raise ValueError(
                        f"Validation failed for '{func.__name__}' "
                        f"with validator '{validator.__name__}'"
                    )
            return func(*args, **kwargs)

        return wrapper

    return decorator


def cache_result(maxsize: int = 128) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Decorator to cache function results using LRU cache.

    Args:
        maxsize: Maximum cache size.

    Returns:
        Decorator function.

    Example:
        >>> @cache_result(maxsize=100)
        ... def expensive_computation(x: int) -> int:
        ...     return x ** 2
    """

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        return functools.lru_cache(maxsize=maxsize)(func)  # type: ignore[return-value]

    return decorator
