import logging

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
NOISY_LIBRARIES = ("httpx", "httpx2", "httpcore", "httpcore2", "faster_whisper", "piper")


def setup_logging(level: int = logging.INFO) -> None:
    """Configure console logging for JARVIS."""
    logging.basicConfig(level=level, format=LOG_FORMAT, force=True)
    for name in NOISY_LIBRARIES:
        logging.getLogger(name).setLevel(logging.WARNING)