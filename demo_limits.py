import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class DemoLimitsMiddleware(BaseHTTPMiddleware):

    def __init__(self, app):
        super().__init__(app)
        self.window_start = time.monotonic()
        self.total_requests = 0
        self.client_requests = {}

    async def dispatch(self, request, call_next):

        if not request.url.path.startswith(
            ("/devices", "/bookmarks")
        ):
            return await call_next(request)

        # Limit request body size to 8 KB
        if request.method == "POST":

            length = request.headers.get("content-length")

            if length is None:
                return JSONResponse(
                    {"detail": "Content-Length required"},
                    status_code=411
                )

            try:
                if not 0 <= int(length) <= 8192:
                    return JSONResponse(
                        {"detail": "Request too large"},
                        status_code=413
                    )
            except ValueError:
                return JSONResponse(
                    {"detail": "Invalid Content-Length"},
                    status_code=400
                )

        # Reset request counts every minute
        now = time.monotonic()

        if now - self.window_start >= 60:
            self.window_start = now
            self.total_requests = 0
            self.client_requests.clear()

        client = request.client.host if request.client else "unknown"

        count = self.client_requests.get(client, 0)

        if count >= 30 or self.total_requests >= 120:
            return JSONResponse(
                {"detail": "Too many requests. Please try again later."},
                status_code=429,
                headers={"Retry-After": "60"}
            )

        self.client_requests[client] = count + 1
        self.total_requests += 1

        return await call_next(request)