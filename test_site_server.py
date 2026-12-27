from fastapi.middleware.cors import  CORSMiddleware
from fastapi import FastAPI, Request
import uvicorn, asyncio, messaging_system, json

from contextlib import asynccontextmanager
from src.core import the_system, state_ready_system


#dict to keep of tasks for current ids
id_task_dict: dict[str, asyncio.Task] = {}

#dict to store a list of text and attachments, for a particular id
message_batch_dict: dict[str, list] = {}
   
BATCH_TIME: int = 30


#*****BOOT FUNCTION*****
@asynccontextmanager 
async def boot(app):
    boot_tasks: list[asyncio.Task] = []

    #pending state check
    for key in messaging_system.redis_log.redis_client.keys("pending_state_*"):
        state_str: str = messaging_system.redis_log.read_value(key) or ""
        state_dict: dict = json.loads(state_str) 
        id: str = key.removeprefix("pending_state_")
        
        #start task on own thread then append to keep track
        boot_tasks.append(asyncio.create_task(asyncio.to_thread(state_ready_system, state_dict, id, "test_site")))
    yield

app = FastAPI(lifespan=boot)
#enable CORs with CORSMiddleware, so that POSTs from the test-site can be accepted by this server from there. 
#its done by passing in, allow_origins=["*"], which lets this server accept POSTs from any site, and thus also test-site
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST", "OPTIONS"], allow_headers=["Content-Type"])

#the batch funciton
async def batch(id: str):
    #begin the clock for the current id 
    #use await since reset if recall for same id
    await asyncio.sleep(BATCH_TIME) 
    
    #debug log
    print(f"CURRENT MESSAGE BATCH:\n{message_batch_dict[id]}")
    
    #create batch to send for the particular id
    message_batch: list = message_batch_dict[id] 
    
    #remove the data for the particular id, after batch created
    del id_task_dict[id]
    del message_batch_dict[id]

    #call function to process the message_batch by using: await asyncio.to_thread(run_system, mams_args)
    #to create a worker thread for the current id to process the message without ever stopping the program 
    await asyncio.to_thread(the_system, message_batch, "test_site", id)

#process POST requests sent to the url/testSite/webhook 
@app.post("/test-site/webhook")
async def test_site_webhook(request: Request):
    #use await because the data from request does not come all at once
    #thus wait for it all to come and while still listing for more post
    data: dict = await request.json()
    

    #extract the data for a particular id
    id: str = data["id"]
    #extract text and attachments from particular id
    text: str | None = data.get("text")
    attachments: list | None = data.get("attachments") 
    
    #new ids
    if(id not in id_task_dict):
        #*****CREATE DATA FOR NEW ID*****
        #for the particular id, add the text and attachments to a list
        message_batch_dict[id] = [text, attachments]
        
        #*****BEGIN TASK FOR NEW ID*****
        #begin task for the current id, and thus start the clock of time BATCH_TIME
        id_task_dict[id] = asyncio.create_task(batch(id))

    #ids that are in countdown
    else:
        #******APPEND NEW DATA*****
        #append the new data, of text and attachments, that just came in. 
        #for a user that had a task running, and thus was counting down from BATCH_TIME
        message_batch_dict[id].append(text)
        message_batch_dict[id].append(attachments)
        
        #*****RESET TASK******
        #cancel task
        id_task_dict[id].cancel()
        #start task again
        id_task_dict[id] = asyncio.create_task(batch(id))

if(__name__ == "__main__"):
    uvicorn.run(app, port=8000)

