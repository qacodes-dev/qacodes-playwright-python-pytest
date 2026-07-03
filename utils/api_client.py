"""Thin wrapper around Playwright's APIRequestContext for pre-test data setup.

Kept stateless so it is safe to share at session scope.
"""
from playwright.sync_api import APIRequestContext, APIResponse


class ApiClient:
    def __init__(self, request_context: APIRequestContext, base_url: str) -> None:
        self._request = request_context
        self.base_url = base_url

    def health_check(self) -> APIResponse:
        """Confirm the app under test is reachable before a test drives it."""
        response = self._request.get(self.base_url)
        assert response.ok, f"App under test not reachable: HTTP {response.status}"
        return response

    def get(self, path: str, **kwargs) -> APIResponse:
        return self._request.get(path, **kwargs)

    def post(self, path: str, **kwargs) -> APIResponse:
        return self._request.post(path, **kwargs)
