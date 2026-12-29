from fastapi.middleware.cors import  CORSMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request

import uvicorn, asyncio, messaging_system, json
from src.core import the_system, process_state

#*****BATCH DICTS*****
#dict to keep of tasks for current ids
id_task_dict: dict[str, asyncio.Task] = {}
#dict to store a list of text and attachments, for a particular id
message_batch_dict: dict[str, list] = {}

CHANNEL: str = "test_site"
BATCH_TIME: int = 30

#*****BOOT FUNCTION*****
@asynccontextmanager 
async def boot(app):
    boot_tasks: list[asyncio.Task] = []
    
    #recover any states that were processing
    messaging_system.pending_state_recover(process_state, boot_tasks, CHANNEL)
    
    #check the checker_restricted states 
    messaging_system.checker_restricted_check(CHANNEL)
    
    #message batch recover
    messaging_system.message_batch_recover(message_batch_dict, id_task_dict, the_system, BATCH_TIME, CHANNEL)

    yield

#create app
app = FastAPI(lifespan=boot)

#enable CORs with CORSMiddleware, so that POSTs from the test-site can be accepted by this server from there. 
#its done by passing in, allow_origins=["*"], which lets this server accept POSTs from any site, and thus also test-site
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST", "OPTIONS"], allow_headers=["Content-Type"])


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

        #write that data to redis in case of crash 
        messaging_system.redis_log.write_value(f"message_batch_{id}_{CHANNEL}", message_batch_dict[id])
        
        #*****BEGIN TASK FOR NEW ID*****
        #begin task for the current id, and thus start the clock of time BATCH_TIME
        id_task_dict[id] = asyncio.create_task(messaging_system.process_batch(id, message_batch_dict, id_task_dict, the_system, BATCH_TIME, CHANNEL))

    #ids that are in countdown
    else:
        #******APPEND NEW DATA*****
        #append the new data, of text and attachments, that just came in. 
        #for a user that had a task running, and thus was counting down from BATCH_TIME
        message_batch_dict[id].append(text)
        message_batch_dict[id].append(attachments)
        
        #write that data to redis in case of crash 
        messaging_system.redis_log.write_value(f"message_batch_{id}_{CHANNEL}", message_batch_dict[id])

        #*****RESET TASK******
        #cancel task
        id_task_dict[id].cancel()
        #start task again
        id_task_dict[id] = asyncio.create_task(messaging_system.process_batch(id, message_batch_dict, id_task_dict, the_system, BATCH_TIME, CHANNEL))

if(__name__ == "__main__"):
    uvicorn.run(app, port=8000)

