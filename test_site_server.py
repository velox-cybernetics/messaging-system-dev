from fastapi import FastAPI, Request
from fastapi.middleware.cors import  CORSMiddleware
import uvicorn, asyncio 

from src.core import run_system

app = FastAPI()

#enable CORs with CORSMiddleware, so that POSTs from the test-site can be accepted by this server from there. 
#its done by passing in, allow_origins=["*"], which lets this server accept POSTs from any site, and thus also test-site
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST", "OPTIONS"], allow_headers=["Content-Type"])


state_dict: dict[str, asyncio.Task] = {}
message_batch_dict: dict[str, list] = {}

#main batch function for blooio 
async def batch(id: str):
    await asyncio.sleep(30) 
    
    print(f"CURRENT MESSAGE BATCH:\n{message_batch_dict[id]}")

    current_message_batch: list = message_batch_dict[id] 

    del state_dict[id]
    del message_batch_dict[id]

    #call the system with await asyncio.to_thread(run_system, mams_args), to create a worker thread for current id to process without stopping program ever
    await asyncio.to_thread(run_system, current_message_batch, "blooio", id)

#process post requests sent to the testSite/webhook endpoint
@app.post("/testSite/webhook")
async def test_site_webhook(request: Request):
    #use await because the data from request does not come all at once, thus wait for it all to come and while still listing for more post
    data: dict = await request.json()
    

    #extract important pieces from the data
    id: str = data["id"]
    text: str | None = data.get("text")
    attachments: list = data.get("attachments") or []
 
    if(id not in state_dict):
        #create the list of messages and add the initial message(where a message is text + attachments)
        message_batch_dict[id] = [text, attachments]

        #start the clock for the current id
        state_dict[id] = asyncio.create_task(batch(id))
    else:
        #append the new message that came in for user that was in countdown
        message_batch_dict[id].append(text)
        message_batch_dict[id].append(attachments)

        #cancel timer for current id
        state_dict[id].cancel()

        #start timer again for curretn id
        state_dict[id] = asyncio.create_task(batch(id))

if(__name__ == "__main__"):
    uvicorn.run(app, port=8000)

