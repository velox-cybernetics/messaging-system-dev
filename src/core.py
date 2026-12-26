import messaging_system as ms
import json

#restricted router
from src.model_instructions.route_analyze_enforce import router_instr_criteria 
from src.helpers import branches

#******GLOBALS******
BUSINESS_TZ: str = "America/Los_Angeles"

    
#******the system*****
def the_system(messaging_batch: list, channel: str, id: str) -> None: 
    #******STATE CHECK******
    restricted_user: str | None = ms.redis_log.read_value(f"restricted_{id}")
    checker_restricted: str | None = ms.redis_log.read_value(f"checker_restricted_{id}")
        
    #RESTRICED CHECK
    if(restricted_user is not None):   
        #restriced router
        state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
        restricted_route_results: tuple = ms.restricted_router(state, id, channel, router_instr_criteria.restricted_router_criteria, router_instr_criteria.restriced_router_instructions)
        print(restricted_route_results)  

        route_result: str = restricted_route_results[0]
        route_confidence: float = restricted_route_results[1]
        
        if(route_confidence > 0.65):
            if(route_result == "s_p"):
                branches.service_pricing_branch(state, id, channel)
            elif(route_result == "b_o"):
                branches.business_operation_branch(state, id, channel)
            else:
                branches.general_text_branch(state, id, channel)
        else:
            ms.redis_log.redis_write_msg(f"system_response_{id}", "")#write val to ensure consistent message history
            ms.redis_log.delete_value(f"pending_state_{id}")
            return None

        return None
    
    #CHECKER RESTRICTED CHECK
    if(checker_restricted is not None):
        system_response: str | None = ms.redis_log.read_value(f"response_for_{id}")

        #if there is a response in the system_response log, then send that, and unrestrict
        if(system_response is not None):
            ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)#create state to keep msg_history consistent
            ms.redis_log.delete_value(f"checker_restricted_{id}")#remove user from the checker_restricted state
            
            #send reply and remove response sent 
            ms.send_reply(system_response, id, channel)
            ms.redis_log.delete_value(f"response_for_{id}")

            return None

        #if no response in there notify the dev user messaged in again
        else:
            print(f"User {id} is in checker_restricted state, and waiting on response plus system update, skipping")#notify

            ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)#create state to keep msg_history consistent
            ms.redis_log.redis_write_msg(f"system_response_{id}", "")#write a empty msg for a consistent msg_history

            ms.dev_send_discord(f"{id} still needs response and update!", id)#send dev hil 
            return None 
    
    #*****SPAM CHECK******
    user_msg: dict = ms.user_message_create(messaging_batch, channel, id) or {}
    user_text: str = user_msg.get("user_text") or ""
    is_spam: bool = ms.spam_checker(user_text)
    if(is_spam):
        return None #skip
    

    #******FORM STATE******
    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)

    #*****ROUTE STATE*****
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria, router_instr_criteria.router_instructions)
    print(route_results)  
    route_result: str = route_results[0]
        

    #******ROUTE TO BRANCH******
    branches.route_to_branch(route_result, state, id, channel)
