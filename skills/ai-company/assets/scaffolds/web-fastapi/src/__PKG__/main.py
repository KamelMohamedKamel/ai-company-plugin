from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from importlib.resources import files
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Form, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from __PKG__ import SITE_NAME, __version__
from __PKG__.config import Settings
from __PKG__.models import ContactIn, ContactOut, ErrorResponse
from __PKG__.repositories import SqliteMessageRepository
from __PKG__.services import ContactService, SpamRejectedError

PACKAGE_DIR = Path(str(files("__PKG__")))
templates = Jinja2Templates(directory=PACKAGE_DIR / "templates")

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def get_contact_service(request: Request) -> ContactService:
    service: ContactService = request.app.state.contact_service
    return service


ServiceDep = Annotated[ContactService, Depends(get_contact_service)]

api = APIRouter(prefix="/api")
pages = APIRouter()


@api.post(
    "/contact",
    status_code=201,
    response_model=ContactOut,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def submit_contact(contact: ContactIn, service: ServiceDep) -> ContactOut | JSONResponse:
    try:
        return ContactOut(id=service.submit(contact))
    except SpamRejectedError:
        return JSONResponse(
            {"error": {"code": "rejected", "message": "Message rejected."}}, status_code=400
        )


@pages.get("/", response_class=HTMLResponse)
def home(request: Request, sent: int = 0) -> HTMLResponse:
    return templates.TemplateResponse(
        request, "index.html", {"site_name": SITE_NAME, "sent": bool(sent), "errors": {}}
    )


@pages.post("/contact", response_class=HTMLResponse, response_model=None)
def contact_form(
    request: Request,
    service: ServiceDep,
    name: Annotated[str, Form()] = "",
    email: Annotated[str, Form()] = "",
    message: Annotated[str, Form()] = "",
    website: Annotated[str, Form()] = "",
) -> HTMLResponse | RedirectResponse:
    form = {"name": name, "email": email, "message": message, "website": website}
    try:
        service.submit(ContactIn(**form))
    except ValidationError as exc:
        errors = {str(err["loc"][0]): err["msg"] for err in exc.errors()}
        context = {"site_name": SITE_NAME, "sent": False, "errors": errors, "form": form}
        return templates.TemplateResponse(request, "index.html", context, status_code=422)
    except SpamRejectedError:
        pass
    return RedirectResponse("/?sent=1#contact", status_code=303)


@pages.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    app = FastAPI(
        title=SITE_NAME,
        version=__version__,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None,
        openapi_url=None if settings.is_production else "/openapi.json",
    )
    app.state.contact_service = ContactService(SqliteMessageRepository(settings.database_path))

    if settings.allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(settings.allowed_origins),
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

    @app.middleware("http")
    async def security_headers(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        response.headers.update(SECURITY_HEADERS)
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response

    app.mount("/static", StaticFiles(directory=PACKAGE_DIR / "static"), name="static")
    app.include_router(api)
    app.include_router(pages)
    return app
