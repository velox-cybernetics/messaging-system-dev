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

from helpers import customer, example_push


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


#*****EXAMPLES*****
#same types the example box has
EXAMPLE_TYPES: list[str] = ["route", "analyzer", "response", "enforcer", "regen"]

#like s_p, s_p_0 or c_s_aa, it ends up in a github path so nothing else gets through
EXAMPLE_CODE_PATTERN: str = r"[a-z]{1,3}(_[a-z]{1,3}){0,2}(_[0-9]{1,2})?"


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


#*****TESTING*****
#receives POST requests from a running test, the model writes the customers next text off the script and what the system said last
async def test_message_hook(request: Request):
    #*****CHECKS*****
    if(REDIS_URL == "" or REDIS_TOKEN == "" or customer.OPENROUTER_API_KEY == ""):
        return JSONResponse({"error": "OPENROUTER_API_KEY, UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site."}, status_code=503)

    body: dict = await request.json()

    id: str = str(body.get("id", ""))

    if(re.fullmatch(TEST_ID_PATTERN, id) is None):
        return JSONResponse({"error": "only test ids get a customer"}, status_code=400)

    #the model costs money and the site is public, so it only writes for ids the system has really heard from
    logged_keys: int = await redis_command(["EXISTS", f"user_message_{id}", f"previous_conversation_summary_{id}"])

    if(logged_keys == 0):
        return JSONResponse({"error": "the system never logged a message from this id"}, status_code=400)


    #*****WRITE*****
    try:
        customer_text: str = await customer.write_customer_message(body["conversation"], body["script"], body["next_message"], body["settings"])

    #the reason goes back to the page, so it shows in the chat right where the test stopped
    except RuntimeError as error:
        print(error)

        return JSONResponse({"error": str(error)}, status_code=502)

    return {"text": customer_text}

#receives POST requests from a running test every few seconds, hands back whatever the system did since the last one
async def test_update_hook(id: str):
    if(REDIS_URL == "" or REDIS_TOKEN == ""):
        return JSONResponse({"error": "UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site."}, status_code=503)

    if(re.fullmatch(TEST_ID_PATTERN, id) is None):
        return JSONResponse({"error": "only test ids can be read"}, status_code=400)


    #*****REPLIES*****
    #counted before taking the replies, a reply is always sent before its logged, so a new count means its reply is already here
    responses_logged: int = await redis_command(["LLEN", f"system_response_{id}"])

    saved_packets: list[str] | None = await redis_command(["LPOP", f"saved_replies_{id}", "100"])

    packets: list[dict] = []

    if(saved_packets is not None):
        for saved_packet in saved_packets:
            packets.append(json.loads(saved_packet))


    #*****HILS*****
    #the pending state is there while the system is working on a reply
    restricted, checker_restricted, pending_state = await redis_command(["MGET", f"restricted_{id}", f"checker_restricted_{id}", f"pending_state_{id}"])

    #only the hils that dont show in the info of a reply, the page spots the rest by their branch
    hils: list[str] = []

    #a 1 means custom services got its pics, the other branches write user_restricted
    if(restricted == '"1"'):
        hils.append("custom job")

    if(checker_restricted is not None):
        hils.append("checker_restricted, needs the dev")

    return {"packets": packets, "hils": hils, "responses_logged": responses_logged, "pending": pending_state is not None}


#*****EXAMPLES IN*****
#receives POST requests from the example box, adds the example to the systems files and pushes it to github
async def push_example_hook(request: Request):
    #*****CHECKS*****
    if(REDIS_URL == "" or REDIS_TOKEN == "" or example_push.GITHUB_TOKEN == ""):
        return JSONResponse({"error": "GITHUB_TOKEN, UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN isn't set on the site"}, status_code=503)

    body: dict = await request.json()

    id: str = str(body.get("id", ""))

    example_type: str = str(body.get("type", ""))

    code: str = str(body.get("code", ""))

    if(re.fullmatch(TEST_ID_PATTERN, id) is None):
        return JSONResponse({"error": "only test chats can push"}, status_code=400)

    if(example_type not in EXAMPLE_TYPES):
        return JSONResponse({"error": "no such example type"}, status_code=400)

    #info never made it to the page, so nobody knows which branch wrote the reply
    if(re.fullmatch(EXAMPLE_CODE_PATTERN, code) is None):
        return JSONResponse({"error": "no branch logged for this reply"}, status_code=400)

    #the site is public and this writes to the system, so it only pushes for ids the system has really heard from
    logged_keys: int = await redis_command(["EXISTS", f"user_message_{id}", f"previous_conversation_summary_{id}"])

    if(logged_keys == 0):
        return JSONResponse({"error": "the system never logged a message from this id"}, status_code=400)


    #*****PUSH*****
    try:
        file_path, number = await example_push.push_example(example_type, code, str(body["text"]))

    #the reason goes back to the page, so it shows on the button
    except RuntimeError as error:
        print(f"EXAMPLE PUSH: {error}")

        return JSONResponse({"error": str(error)}, status_code=502)

    return {"file": file_path, "number": number}


#*****ROUTES*****
#hands back a dict or a jsonresponse, so no response model
app.add_api_route("/api/webhook/chats/messages", reply_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/stream", stream_hook, methods=["GET"], response_class=EventSourceResponse)

app.add_api_route("/api/file", file_upload_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/file/{file_key}", file_hook, methods=["GET"], response_model=None)

app.add_api_route("/api/reset", reset_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/user_messages", user_messages_hook, methods=["GET"], response_model=None)

app.add_api_route("/api/test_message", test_message_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/test_update", test_update_hook, methods=["POST"], response_model=None)

app.add_api_route("/api/push_example", push_example_hook, methods=["POST"], response_model=None)
