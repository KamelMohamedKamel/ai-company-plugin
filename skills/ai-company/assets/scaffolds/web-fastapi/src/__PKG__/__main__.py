import uvicorn

uvicorn.run(
    "__PKG__.main:create_app",
    factory=True,
    host="127.0.0.1",
    port=8000,
    reload=True,
)
