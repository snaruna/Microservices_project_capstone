from fastapi import Request
import logging

logging.basicConfig(level=logging.INFO)

async def log_request(request: Request):
    body = await request.body()
    logging.info(f"Request: {request.method} {request.url} Body: {body.decode()}")

async def log_response(response):
    logging.info(f"Response: {response.status_code} {response.body}")
    return response