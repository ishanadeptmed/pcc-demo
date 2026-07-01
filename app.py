import json

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI()

templates = Jinja2Templates(directory="templates")


def load_config():
    with open("config.json") as f:
        return json.load(f)


def load_token():
    with open("token.json") as f:
        return json.load(f)


def save_token(token):
    with open("token.json", "w") as f:
        json.dump(token, f, indent=2)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request},
    )


@app.get("/login")
def login():
    cfg = load_config()

    auth_url = (
        f"{cfg['base_url']}/fhir/oauth/authorize"
        f"?response_type=code"
        f"&client_id={cfg['client_id']}"
        f"&redirect_uri={cfg['redirect_uri']}"
        f"&scope={cfg['scope']}"
    )

    return RedirectResponse(auth_url)


@app.get("/callback")
async def callback(code: str):
    cfg = load_config()

    token_url = f"{cfg['base_url']}/fhir/oauth/token"

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": cfg["redirect_uri"],
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(token_url, data=data)

    token = response.json()

    save_token(token)

    return RedirectResponse("/")


@app.get("/careteam", response_class=HTMLResponse)
async def careteam(request: Request):

    cfg = load_config()
    token = load_token()

    tenant = "YOUR_TENANT_ID"

    headers = {
        "Authorization": f"Bearer {token['access_token']}"
    }

    url = f"{cfg['fhir_url']}/{tenant}/CareTeam"

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)

    return templates.TemplateResponse(
        "result.html",
        {
            "request": request,
            "result": response.json()
        }
    )