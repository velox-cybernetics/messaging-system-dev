#*****IMPORTS*****
import asyncio
import base64
import json
import os
import re
import secrets
import time

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.sse import EventSourceResponse


#*****SETTINGS*****
#upstash rest login, same two names the systems use
REDIS_URL: str = os.getenv("UPSTASH_REDIS_REST_URL") or ""

REDIS_TOKEN: str = os.getenv("UPSTASH_REDIS_REST_TOKEN") or ""

#the system sends this as a bearer token, so nobody else can send POST requests here
WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET") or ""

#the page makes ids like test_ plus hex, the id lands in an upstash url so nothing else gets through
ID_PATTERN: str = r"[A-Za-z0-9_-]{1,64}"

#exactly what the page makes, the site is public so reset and reading can only ever touch test ids
TEST_ID_PATTERN: str = r"test_[0-9a-f]{32}"


#*****ID KEYS*****
#every redis key kept for an id, the id goes on the end, saved_replies_ is the sites own and the rest are the systems
ID_KEYS: list[str] = ["user_message_", "system_response_", "previous_conversation_summary_", "pending_state_", "pending_pics_", "restricted_", "checker_restricted_", "saved_replies_"]


#*****FILES*****
#vercel turns away bodies over 4.5mb, so files stop at 4mb to stay clear of it
FILE_MAX_BYTES: int = 4 * 1024 * 1024

#file keys are 32 random hex chars, anything else isnt a file
FILE_KEY_PATTERN: str = r"[0-9a-f]{32}"


#*****TIMINGS*****
#a saved reply nobody picks up is gone after a day
SAVED_SECONDS: int = 86400

#vercel cuts a function at 300s, a stream ends after 140s quiet or once past 140s, worst case 140 + 140 = 280 < 300
STREAM_SECONDS: int = 140


#*****APP*****
#vercel looks for this exact name, docs stay off since the site is public
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


#*****REDIS*****
#runs one redis command over the upstash rest api and hands back its result
async def redis_command(command: list[str]) -> str | int | list[str] | None:
    headers: dict[str, str] = {"Authorization": f"Bearer {REDIS_TOKEN}"}

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(REDIS_URL, headers=headers, json=command)

    if(response.status_code != 200):
        raise RuntimeError(f"REDIS: {command[0]} failed {response.status_code}: {response.text}")

    return response.json()["result"]


#*****REPLIES IN*****
#receives POST requests from send_test_site with recipient and text, it gets saved then the page gets poked to come take it
async def reply_hook(request: Request):
    #*****CHECKS*****
    #nothing works till these are set on vercel
    if(WEBHOOK_SECRET == "" or REDIS_URL == "" or REDIS_TOKEN == ""):
        return JSONResponse({"error": "WEBHOOK_SECRET, UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site."}, status_code=503)

    if(request.headers.get("Authorization") != f"Bearer {WEBHOOK_SECRET}"):
        print("REPLY REJECTED: the secret is missing or wrong")

        return JSONResponse({"error": "unauthorized"}, status_code=401)

    body: dict = await request.json()

    #recipient is the pages conversation id, the system hands it back as is
    id: str = str(body.get("recipient", ""))

    #the id says which page gets it, a reply without one has nowhere to go
    if(re.fullmatch(ID_PATTERN, id) is None):
        return JSONResponse({"error": "reply needs the recipient id its message came with"}, status_code=400)

    #page shape, id picks the page and message becomes the bubble
    packet: dict = {"id": id, "message": str(body.get("text", ""))}

    #analyzer codes, enforcer result and such, comes in its own POST right after the reply
    if("info" in body):
        packet["info"] = body["info"]


    #*****SAVE AND POKE*****
    saved_key: str = f"saved_replies_{id}"

    #saved first, so a page thats between streams still gets it once it reconnects
    await redis_command(["RPUSH", saved_key, json.dumps(packet)])

    await redis_command(["EXPIRE", saved_key, str(SAVED_SECONDS)])

    #wakes up the pages stream, it takes everything saved
    await redis_command(["PUBLISH", f"replies_{id}", "new"])

    return {"status": "ok"}


#*****FILES IN*****
#receives POST requests from the page with one file, saves it for a day and hands back the path it lives at
async def file_upload_hook(request: Request):
    if(REDIS_URL == "" or REDIS_TOKEN == ""):
        return JSONResponse({"error": "UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site."}, status_code=503)

    file_type: str = request.headers.get("Content-Type", "")

    if(file_type == ""):
        file_type = "application/octet-stream"

    file_bytes: bytes = await request.body()

    if(len(file_bytes) == 0 or len(file_bytes) > FILE_MAX_BYTES):
        return JSONResponse({"error": "file is empty or over 4mb"}, status_code=413)

    #random key, so nobody can guess the url of a file
    file_key: str = secrets.token_hex(16)

    #redis only holds text, so the bytes go in as base64
    saved_file: str = json.dumps({"type": file_type, "bytes": base64.b64encode(file_bytes).decode()})

    await redis_command(["SET", f"file_{file_key}", saved_file, "EX", str(SAVED_SECONDS)])

    return {"path": f"/api/file/{file_key}"}


#*****FILES OUT*****
#the system opens the file url, this hands back the saved file as is
async def file_hook(file_key: str):
    if(re.fullmatch(FILE_KEY_PATTERN, file_key) is None):
        return JSONResponse({"error": "no such file"}, status_code=404)

    saved_file: str | None = await redis_command(["GET", f"file_{file_key}"])

    #never existed or its day is up
    if(saved_file is None):
        return JSONResponse({"error": "no such file"}, status_code=404)

    file: dict = json.loads(saved_file)

    #sandbox so an uploaded html or svg cant run scripts on the site
    return Response(base64.b64decode(file["bytes"]), media_type=file["type"], headers={"Content-Security-Policy": "sandbox"})


#*****REPLIES OUT*****
#the page listens here, each poke sends it the saved replies, the browser reconnects by itself once this ends
async def stream_hook(id: str):
    #*****SUBSCRIBE*****
    #the id goes into the upstash url, so only plain page ids get through
    if(re.fullmatch(ID_PATTERN, id) is None):
        return

    saved_key: str = f"saved_replies_{id}"

    subscribe_url: str = f"{REDIS_URL}/subscribe/replies_{id}"

    headers: dict[str, str] = {"Authorization": f"Bearer {REDIS_TOKEN}", "Accept": "text/event-stream"}

    stream_start: float = time.monotonic()

    #a read waits STREAM_SECONDS at most, so a quiet stream ends by itself
    async with httpx.AsyncClient(timeout=httpx.Timeout(10, read=STREAM_SECONDS)) as client:
        async with client.stream("POST", subscribe_url, headers=headers) as subscription:
            if(subscription.status_code != 200):
                print(f"STREAM: upstash subscribe failed {subscription.status_code}")

                return


            #*****RELAY*****
            try:
                async for line in subscription.aiter_lines():
                    #the subscribe line or a poke, either way every saved reply goes out oldest first
                    if(line.startswith("data:")):
                        packet_text: str | None = await redis_command(["LPOP", saved_key])

                        while(packet_text is not None):
                            yield json.loads(packet_text)

                            packet_text = await redis_command(["LPOP", saved_key])

                    #wraps up before vercel cuts it off
                    if(time.monotonic() - stream_start > STREAM_SECONDS):
                        break

            #nothing came down the line for STREAM_SECONDS, so it just ends
            except httpx.ReadTimeout:
                pass


#*****RESET*****
#receives POST requests from the reset icon, wipes everything redis has on the id
async def reset_hook(id: str):
    if(REDIS_URL == "" or REDIS_TOKEN == ""):
        return JSONResponse({"error": "UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site."}, status_code=503)

    if(re.fullmatch(TEST_ID_PATTERN, id) is None):
        return JSONResponse({"error": "only test ids can be reset"}, status_code=400)

    #imported here since it logs into redis on import, up top it would crash the site when the login isnt set
    from messaging_system._includes.log_tools import redis_log

    for id_key in ID_KEYS:
        await asyncio.to_thread(redis_log.delete_value, f"{id_key}{id}")

    print(f"RESET: cleared everything for {id}")

    return {"status": "ok"}


#*****USER MESSAGES*****
#hands the page every message batch the system logged for the id, oldest first, examples build their state from it
async def user_messages_hook(id: str):
    if(REDIS_URL == "" or REDIS_TOKEN == ""):
        return JSONResponse({"error": "UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site."}, status_code=503)

    if(re.fullmatch(TEST_ID_PATTERN, id) is None):
        return JSONResponse({"error": "only test ids can be read"}, status_code=400)

    saved_messages: list[str] = await redis_command(["LRANGE", f"user_message_{id}", "0", "-1"])

    user_messages: list[dict] = []

    for saved_message in saved_messages:
        user_messages.append(json.loads(saved_message))

    return {"user_messages": user_messages}


#*****ROUTES*****
#hands back a dict or a jsonresponse, so no response model
app.add_api_route("/api/webhook/chats/messages", reply_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/stream", stream_hook, methods=["GET"], response_class=EventSourceResponse)

app.add_api_route("/api/file", file_upload_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/file/{file_key}", file_hook, methods=["GET"], response_model=None)

app.add_api_route("/api/reset", reset_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/user_messages", user_messages_hook, methods=["GET"], response_model=None)
