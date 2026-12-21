from fastapi import FastAPI, Request, Form, Path, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.responses import Response
from starlette.middleware.sessions import SessionMiddleware
from DataBase import get_connection
from Initialise import create_table
from contextlib import asynccontextmanager
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(
    title="FastAPI Learning",
    description="FastAPI application with Jinja2",
    version="1.0.0",
    lifespan=lifespan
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

test = True

USERNAME = os.getenv("APP_USERNAME")
PASSWORD = os.getenv("APP_PASSWORD")
VERIFY = os.getenv("VERIFY")
ADMIN = os.getenv("ADMIN", "False")

if test:
    app.mount(
        "/static-test",
        StaticFiles(directory="static-test"),
        name="static-test"
    )

    templates = Jinja2Templates(directory="templates-test")

else:
    app.mount(
        "/static",
        StaticFiles(directory="static"),
        name="static"
    )

    templates = Jinja2Templates(directory="templates")

def get_db():
    connection = get_connection()

    if connection is None:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable"
        )

    try:
        yield connection
    finally:
        connection.close()

@app.head("/")
async def home_head():
    return Response(status_code=200)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, connection = Depends(get_db)):
    cursor = connection.cursor()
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

        cursor.execute("SELECT user FROM person ")
        rows = cursor.fetchall()
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"title": "Welcome Back!", "People": [row[0] for row in rows]}
        )
        cursor.close()

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, connection = Depends(get_db)):
    if not request.session.get("VERIFY"):
        return RedirectResponse(
            url="/",
            status_code=303
        )
    cursor = connection.cursor()
    username = request.session.get("APP_USERNAME")
    cursor.execute("SELECT user FROM person ")
    rows = cursor.fetchall()
    cursor.execute("SELECT bal FROM person WHERE user = %s", (username,))
    balance = cursor.fetchone()
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"verified": True, "title": "FastAPI Application", "login": request.session.get("APP_USERNAME"), "Balance": "$" + str(balance[0]), "uid" : [row[0] for row in rows]}
    )
    cursor.close()

@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request, connection = Depends(get_db)):
    if not request.session.get("ADMIN"):
        return RedirectResponse(
            url="/",
            status_code=303
        )
    cursor = connection.cursor()
    cursor.execute("SELECT user, bal FROM person")
    rows = cursor.fetchall()
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={"verified" : True, "uid" : zip([row[0] for row in rows], [row[1] for row in rows]), "people" : [row[0] for row in rows]}
    )
    cursor.close()

@app.post("/trans")
async def transaction(request: Request, amount: float = Form(...), to: str = Form(...), connection = Depends(get_db)):
    username = request.session.get("APP_USERNAME")
    cursor = connection.cursor()
    cursor.execute("SELECT user FROM person")
    rows = cursor.fetchall()
    cursor.execute(
        "SELECT bal FROM person WHERE user = %s",
        (username,)
    )
    result = cursor.fetchone()
    cursor.execute(
        "SELECT bal FROM person WHERE user = %s",
        (to,)
    )
    result_to = cursor.fetchone()
    if username in [row[0] for row in rows] and to in [row[0] for row in rows] and result[0] >= amount and amount > 0 and to != username:
        cursor.execute(
            "UPDATE person SET bal = bal - %s WHERE user = %s",
            (amount, username)
        )
        cursor.execute(
            "UPDATE person SET bal = bal + %s WHERE user = %s",
            (amount, to)
        )
    connection.commit()
    cursor.close()
    return RedirectResponse(url="/dashboard", status_code=303)

@app.post("/")
async def login_user(request: Request, login: str = Form(...), password: str = Form(...), connection = Depends(get_db)  ):
    cursor = connection.cursor()
    cursor.execute(
    "SELECT user, password FROM person WHERE user = %s",
    (login,)
    )
    result = cursor.fetchone()
    if result is not None and password == result[1]:
        request.session["APP_USERNAME"] = login
        request.session["VERIFY"] = True
        return RedirectResponse(url="/dashboard", status_code=302)
    elif login == "admin" and password == "0941":
        request.session["ADMIN"] = True
        return RedirectResponse(url="/admin", status_code=302)
    else:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"title": "FastAPI Application", "error": "Invalid username or password!"}
        )
    cursor.close()

@app.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)

@app.post("/Cuid/{user}")
async def change_user_id(request: Request, new_user: str = Form(...), user : str = Path(...), connection = Depends(get_db)):
    cursor = connection.cursor()
    cursor.execute("SELECT user FROM person")
    rows = cursor.fetchall()
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    if user in [row[0] for row in rows] and new_user not in [row[0] for row in rows]:
        cursor.execute("UPDATE person SET user = %s WHERE user = %s", (new_user, user))
        connection.commit()
    cursor.close()
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/Cpas/{user}")
async def change_pass(request: Request, new_pass: str = Form(...), user : str = Path(...), connection = Depends(get_db)):
    cursor = connection.cursor()
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    cursor.execute("SELECT user FROM person")
    rows = cursor.fetchall()
    if user in [row[0] for row in rows]:
        cursor.execute("UPDATE person SET password = %s WHERE user = %s", (new_pass, user))
        connection.commit()
    cursor.close()
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/Cbal/{user}")
async def change_bal(request: Request, new_bal: float = Form(...), user : str = Path(...), connection = Depends(get_db)):
    cursor = connection.cursor()
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    cursor.execute("SELECT user FROM person")
    rows = cursor.fetchall()
    if user in [row[0] for row in rows]:
        cursor.execute("UPDATE person SET bal = %s WHERE user = %s", (new_bal, user))
        connection.commit()
    cursor.close()
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/add_user")
async def add_user(request: Request, new_user: str = Form(...), new_pass: str = Form(...), new_bal: float = Form(...), connection = Depends(get_db)):
    cursor = connection.cursor()
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    cursor.execute("SELECT user FROM person")
    rows = cursor.fetchall()
    if new_user not in [row[0] for row in rows] and new_user != "admin":
        cursor.execute(
            """
            INSERT INTO person (user, password, bal)
            VALUES (%s, %s, %s)
            """,
            (new_user, new_pass, new_bal)
        )
        connection.commit()
    cursor.close()
    return RedirectResponse(url="/admin", status_code=303)

@app.post("/delete_user")
async def delete_user(request: Request, user: str = Form(...), connection = Depends(get_db)):
    cursor = connection.cursor()
    if not request.session.get("ADMIN"):
        return RedirectResponse(url="/", status_code=303)
    cursor.execute("SELECT user FROM person")
    rows = cursor.fetchall()
    if user in [row[0] for row in rows]:
        cursor.execute("DELETE FROM person WHERE user = %s", (user,))
        connection.commit()
    cursor.close()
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

