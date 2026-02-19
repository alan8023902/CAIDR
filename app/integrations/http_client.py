import time
import requests


class HttpClient:
    def __init__(self, headers: dict | None = None, timeout: int = 20):
        self.headers = headers or {}
        self.timeout = timeout

    def get_json(self, url: str, params: dict | None = None) -> list | dict:
        response = requests.get(url, headers=self.headers, params=params, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def paged_get(self, url: str, params: dict, max_pages: int = 10, sleep: float = 0.2) -> list[dict]:
        items: list[dict] = []
        for page in range(1, max_pages + 1):
            params_with_page = {**params, "page": page}
            data = self.get_json(url, params_with_page)
            if isinstance(data, dict) and "items" in data:
                data = data["items"]
            if not data:
                break
            items.extend(data)
            time.sleep(sleep)
        return items
