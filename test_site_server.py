from fastapi.middleware.cors import  CORSMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request

import uvicorn, asyncio, messaging_system, json
from src.core import the_system, state_ready_system

#*****BATCH DICTS*****
#dict to keep of tasks for current ids
id_task_dict: dict[str, asyncio.Task] = {}
#dict to store a list of text and attachments, for a particular id
message_batch_dict: dict[str, list] = {}
   
#the batch funciton
async def batch(id: str):
    batch_time: int = 30
    #begin the clock for the current id 
    #use await since reset if recall for same id
    await asyncio.sleep(batch_time) 
    
    print(f"CURRENT MESSAGE BATCH PROCESSING:\n{message_batch_dict[id]}")
    
    #create batch to send for the particular id
    message_batch: list = message_batch_dict[id] 
    
    #remove the data for the particular id, after batch created
    del id_task_dict[id]
    del message_batch_dict[id]
    messaging_system.redis_log.delete_value(f"message_batch_{id}")

    #call function to process the message_batch by using: await asyncio.to_thread(run_system, mams_args)
    #to create a worker thread for the current id to process the message without ever stopping the program 
    await asyncio.to_thread(the_system, message_batch, "test_site", id)

#*****BOOT FUNCTION*****
@asynccontextmanager 
async def boot(app):
    boot_tasks: list[asyncio.Task] = []

    #pending state check
    for key in messaging_system.redis_log.redis_client.keys("pending_state_*"):
        state_str: str = messaging_system.redis_log.read_value(key) or ""
        state_dict: dict = json.loads(state_str) 
        id: str = key.removeprefix("pending_state_")
        
        #create the task on its own thread so system can keep running, and save it so does not go away after 
        boot_tasks.append(asyncio.create_task(asyncio.to_thread(state_ready_system, state_dict, id, "test_site")))

    #checker_restricted check
    for key in messaging_system.redis_log.redis_client.keys("checker_restricted_*"):
        #check for if system response to send is written in db and grab id
        system_response: str = messaging_system.redis_log.read_value(f"system_response_to_send_{id}") or ""
        id: str = key.removeprefix("checker_restriced_")
        
        #if it is there, send it out and unrestrict, since that assumes system info updated and system is good to take over again 
        if(system_response != ""):
            messaging_system.send_reply(system_response, id, "test_site")
            messaging_system.redis_log.delete_value(key)
    
    #batch check
    for key in messaging_system.redis_log.redis_client.keys("message_batch_*"):
        message_batch_str: str = messaging_system.redis_log.read_value(key) or ""
        message_batch_list: list = json.loads(message_batch_str)
        id: str = key.removeprefix("message_batch_")
  
        message_batch_dict[id] = message_batch_list
        id_task_dict[id] = asyncio.create_task(batch(id))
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
        messaging_system.redis_log.write_value(f"message_batch_{id}", message_batch_dict[id])
        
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
        
        #write that data to redis in case of crash 
        messaging_system.redis_log.write_value(f"message_batch_{id}", message_batch_dict[id])

        #*****RESET TASK******
        #cancel task
        id_task_dict[id].cancel()
        #start task again
        id_task_dict[id] = asyncio.create_task(batch(id))

if(__name__ == "__main__"):
    uvicorn.run(app, port=8000)

