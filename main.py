from fastapi import FastAPI, Request, Form, Path
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.responses import Response
from starlette.middleware.sessions import SessionMiddleware
import os

app = FastAPI(
    title="FastAPI Learning",
    description="FastAPI application with Jinja2",
    version="1.0.0"
)

SESSION_SECRET = os.getenv("SESSION_SECRET","ti9AOpCELi-ac82-YhWynwj7I16bgC6YqpAfQ3K4TWYKywmde2SdD5JWFq4QrSxS")

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    session_cookie="fastapi_session",
    max_age=3600,
    same_site="lax",
    https_only=os.getenv("ENVIRONMENT") == "production"
)

uid = {
    "test2": "password",
    "test": "test123"
}

bal = {
    "test": 500.0,
    "test2": 750.0
}

USERNAME = os.getenv("APP_USERNAME")
PASSWORD = os.getenv("APP_PASSWORD")
VERIFY = os.getenv("VERIFY")
ADMIN = os.getenv("ADMIN", "False")

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

templates = Jinja2Templates(directory="templates")

@app.head("/")
async def home_head():
    return Response(status_code=200)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
        if request.session.get("VERIFY"):
            return RedirectResponse(
                url="/dashboard",
                status_code=303
            )
        if request.session.get("ADMIN"):
            return RedirectResponse(
                url="/admin",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"title": "Welcome Back!"}
        )

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    if not request.session.get("VERIFY"):
        return RedirectResponse(
            url="/",
            status_code=303
        )
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"verified": True, "title": "FastAPI Application", "login": request.session.get("APP_USERNAME"), "Balance": "$" + str(bal[request.session.get("APP_USERNAME")]), "uid" : uid}
    )

@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request):
    if not request.session.get("ADMIN"):
        return RedirectResponse(
            url="/",
            status_code=303
        )
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={"bal": bal, "verified" : True, "uid" : uid}
    )

@app.post("/trans")
async def transaction(request: Request, amount: float = Form(...), to: str = Form(...)):
    username = request.session.get("APP_USERNAME")
    if username in bal and to in bal and bal[username] >= amount and amount > 0 and to != username:
        bal[username] -= amount
        bal[to] += amount
    return RedirectResponse(url="/dashboard", status_code=303)

@app.post("/")
async def login_user(request: Request, login: str = Form(...), password: str = Form(...)):
    if login in uid and password == uid[login]:
        request.session["APP_USERNAME"] = login
        request.session["VERIFY"] = True
        return RedirectResponse(url="/dashboard", status_code=302)
    elif login == "admin" and password == "password":
        request.session["ADMIN"] = True
        return RedirectResponse(url="/admin", status_code=302)
    else:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"title": "FastAPI Application", "error": "Invalid username or password!"}
        )

@app.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)

@app.post("/Cuid/{user}")
async def change_user_id(request: Request, new_user: str = Form(...), user : str = Path(...)):
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    if user in uid and new_user not in uid:
        uid[new_user] = uid.pop(user)
        if user in bal:
            bal[new_user] = bal.pop(user)

    return RedirectResponse(url="/admin", status_code=303)

@app.post("/Cpas/{user}")
async def change_pass(request: Request, new_pass: str = Form(...), user : str = Path(...)):
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    if user in uid:
        uid[user] = new_pass
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/Cbal/{user}")
async def change_bal(request: Request, new_bal: float = Form(...), user : str = Path(...)):
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    if user in bal:
        bal[user] = new_bal
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/add_user")
async def add_user(request: Request, new_user: str = Form(...), new_pass: str = Form(...), new_bal: float = Form(...)):
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    if new_user not in uid and new_user != "admin":
        uid[new_user] = new_pass
        bal[new_user] = new_bal
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/delete_user")
async def delete_user(request: Request, user: str = Form(...)):
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    if user in uid and user in bal:
        del uid[user]
        del bal[user]
    return RedirectResponse(url="/admin", status_code=303)

@app.get("/api/status")
async def status():
    return {
        "status": "success",
        "message": "FastAPI is running successfully!"
    }

@app.exception_handler(404)
async def not_found_handler(
    request: Request,
    exc
):
    return templates.TemplateResponse(
        request=request,
        name="not-found.html",
        context={"title": "404 - Page Not Found"},
        status_code=404
    )

