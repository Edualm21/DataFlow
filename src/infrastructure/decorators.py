import functools
import logging
import time
from typing import Any, Callable

from src.domain.exceptions import UnsupportedFormatError

logger = logging.getLogger(__name__)


def log_execution_time(func: Callable) -> Callable:
    """Decorador que mede e loga o tempo de execução de uma função."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.info(f"{func.__qualname__} executou em {elapsed:.4f}s")
        return result

    return wrapper


def validate_file_format(allowed: list[str]) -> Callable:
    """Decorador com parâmetros que valida o formato do arquivo antes de processar."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            fmt = kwargs.get("file_format") or (args[1] if len(args) > 1 else None)
            if fmt and str(fmt).lower() not in [a.lower() for a in allowed]:
                raise UnsupportedFormatError(str(fmt))
            return func(*args, **kwargs)

        return wrapper

    return decorator


def retry(max_attempts: int = 3, backoff: float = 2.0) -> Callable:
    """Decorador de retry com backoff exponencial para operações de I/O."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts:
                        wait = backoff ** (attempt - 1)
                        logger.warning(
                            f"{func.__qualname__} falhou (tentativa {attempt}/{max_attempts}), "
                            f"retentando em {wait:.1f}s: {e}"
                        )
                        time.sleep(wait)
            raise last_exception  # type: ignore[misc]

        return wrapper

    return decorator
