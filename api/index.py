from backend.main import app as backend_app

async def app(scope, receive, send):
    if scope["type"] == "http" and scope["path"].startswith("/api/"):
        scope = dict(scope, path=scope["path"][4:], raw_path=scope.get("raw_path",b"")[4:], root_path="/api")
    await backend_app(scope, receive, send)

