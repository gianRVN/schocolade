import json
import logging
import time
from datetime import datetime

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import Message

logger = logging.getLogger(__name__)


class APILogger(BaseHTTPMiddleware):
    async def set_body(self, request: Request, body: bytes):
        async def receive() -> Message:
            return {"type": "http.request", "body": body}

        request._receive = receive

    async def dispatch(self, request: Request, call_next):
        try:
            login_path = "/user/login"

            start_time = time.time()
            content_type = request.headers.get("Content-Type")
            path = request.url.path

            data = {
                "path": path,
                "method": request.method,
                "query_string": dict(request.query_params),
                "post_params": None,
                "timestamp": datetime.utcnow().isoformat(),
            }

            if request.method == "POST" and content_type == "application/json":
                request_body = await request.body()
                request_json = json.loads(request_body)

                # Hide password in login path
                if path == login_path:
                    request_json["password"] = "***"
                data["post_params"] = request_json

                # TODO - Remove this line below
                # after updating to FastAPI>=0.108.0
                # This is currently needed because request.body() can only
                # be called once. Fixed in FastAPI>=0.108.0
                # https://github.com/tiangolo/fastapi/discussions/8187#discussioncomment-7962889
                await self.set_body(request, request_body)
        except Exception as e:
            logger.error(f"{self.__class__.__name__}: {e}")

        # Getting the response
        response = await call_next(request)

        try:
            execution_time = time.time() - start_time

            data.update(
                {
                    "status_code": response.status_code,
                    "execution_time": str(execution_time),
                }
            )

            # TODO - Stitch with actual API Log service
            # print(data)
        except Exception as e:
            logger.error(f"{self.__class__.__name__}: {e}")

        return response
