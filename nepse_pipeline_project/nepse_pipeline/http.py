from __future__ import annotations

import logging

import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from .config import SETTINGS

logger = logging.getLogger(__name__)


class HttpClient:
    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": SETTINGS.user_agent})

    @retry(
        retry=retry_if_exception_type(requests.RequestException),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def get(self, url: str, **kwargs) -> requests.Response:
        timeout = kwargs.pop("timeout", SETTINGS.request_timeout)
        logger.info("GET %s", url)
        response = self.session.get(url, timeout=timeout, **kwargs)
        response.raise_for_status()
        return response
