"""Run on stdio or a bearer-protected loopback-only Streamable HTTP endpoint."""

import argparse
import os
import secrets

import uvicorn
from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from .server import create_server

HOST = "127.0.0.1"


def local_app(token: str, *, box_reader=None, laser=None) -> ASGIApp:
    if len(token) < 32 or not token.isascii() or not token.isprintable() or " " in token:
        raise ValueError("Set CLAVRE_LOCAL_TOKEN to a random URL-safe token of at least 32 characters.")
    expected = f"Bearer {token}".encode("ascii")
    app = create_server(box_reader=box_reader, laser=laser).streamable_http_app(host=HOST)

    async def authorized(scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            values = Headers(scope=scope).getlist("authorization")
            if len(values) != 1 or not secrets.compare_digest(values[0].encode("latin-1"), expected):
                response = JSONResponse(
                    {"error": "unauthorized"}, status_code=401,
                    headers={"WWW-Authenticate": 'Bearer realm="Clavre local"'},
                )
                await response(scope, receive, send)
                return
        await app(scope, receive, send)

    return authorized


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--http", action="store_true", help="Serve /mcp on loopback instead of stdio.")
    parser.add_argument("--port", type=int, default=4318)
    parser.add_argument("--box", action="store_true", help="Private Box stdio only.")
    parser.add_argument("--allow-export", action="store_true")
    args = parser.parse_args()
    if args.box:
        if args.http:
            parser.error("Box is available only on private stdio")
        from .box import private_monitor
        from .box_server import create_box_server
        create_box_server(private_monitor(), args.allow_export).run(transport="stdio")
        return
    if not args.http:
        create_server().run(transport="stdio")
        return
    token = os.environ.get("CLAVRE_LOCAL_TOKEN", "")
    try:
        app = local_app(token)
    except ValueError as error:
        parser.error(str(error))
    uvicorn.run(app, host=HOST, port=args.port, proxy_headers=False, access_log=False)


if __name__ == "__main__":
    main()
