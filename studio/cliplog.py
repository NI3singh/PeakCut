"""A small rotating log for clipping work. Prompts, transcripts, answers and keys are never written here."""
import contextvars
import logging
import threading
from logging.handlers import RotatingFileHandler

from . import config

_logger = logging.getLogger("peakcut.clipping")
_job = contextvars.ContextVar("peakcut_clipping_job", default="-")
_lock = threading.Lock()


def _setup():
    if _logger.handlers:
        return
    with _lock:
        if _logger.handlers:
            return
        try:
            folder = config.DATA_DIR / "logs"
            folder.mkdir(parents=True, exist_ok=True)
            handler = RotatingFileHandler(folder / "clipping.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
        except OSError:
            handler = logging.NullHandler()
        _logger.addHandler(handler)
        _logger.setLevel(logging.INFO)
        _logger.propagate = False


def bind(job_id):
    return _job.set(job_id or "-")


def reset(token):
    _job.reset(token)


def write(message):
    _setup()
    text = " ".join(str(message).splitlines())[:2000]
    _logger.info("job=%s %s", _job.get(), text)
