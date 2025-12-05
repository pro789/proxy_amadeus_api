# main.py
from fastapi import FastAPI, Request, Header, HTTPException
import httpx
import os
import logging

app = FastAPI(version="1.0.0", title="Vendor Proxy API")

# Load backend URL from environment variable
BACKEND_URL = os.getenv("BACKEND_API_URL")
VENDOR_KEY = os.getenv("VENDOR_API_KEY")

if not BACKEND_URL or not VENDOR_KEY:
    # App will fail early if env not set on startup
    raise Exception("Environment variables BACKEND_API_URL and VENDOR_API_KEY must be set.")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("proxy-api")

@app.get("/proxy")
async def proxy_get(request: Request, x_api_key: str = Header(None)):
    if x_api_key != VENDOR_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    params = dict(request.query_params)
    logger.info(f"Forwarding request → {BACKEND_URL} with params: {params}")
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(BACKEND_URL, params=params)
        return resp.json()
    except Exception as e:
        logger.error("Error contacting backend: %s", e)
        raise HTTPException(status_code=502, detail="Bad Gateway")

@app.post("/proxy")
async def proxy_post(request: Request, x_api_key: str = Header(None)):
    if x_api_key != VENDOR_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    body = await request.json()
    logger.info(f"Forwarding POST → {BACKEND_URL} Body: {body}")
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(BACKEND_URL, json=body)
        return resp.json()
    except Exception as e:
        logger.error("Error contacting backend: %s", e)
        raise HTTPException(status_code=502, detail="Bad Gateway")
