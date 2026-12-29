import messaging_system as ms
import json

#restricted router
from src.model_instructions.route_analyze_enforce import router_instr_criteria 
from src.helpers import branch_functions as bf

#******GLOBALS******
BUSINESS_TZ: str = "America/Los_Angeles"

    
#******the system*****
def the_system(messaging_batch: list, channel: str, id: str) -> None: 
    #*****STATE CHECKS***** 
    if(bf.owner_restricted_check(id, channel)):
        return None
    if(bf.checker_check(messaging_batch, id, channel, BUSINESS_TZ)):
        return None
    if(bf.restricted_check(messaging_batch, id, channel, BUSINESS_TZ)):
        return None
    if(bf.spam_check(messaging_batch, id, channel)):
        return None

    #******FORM STATE******
    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)

    #*****ROUTE STATE*****
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria, router_instr_criteria.router_instructions)
    print(route_results)  
    route_result: str = route_results[0]
        

    #******ROUTE TO BRANCH******
    bf.route_to_branch(route_result, state, id, channel)

def process_state(state: dict, id: str, channel: str) -> None:         
    restricted_user: str | None = ms.redis_log.read_value(f"restricted_{id}")
    checker_restricted: str | None = ms.redis_log.read_value(f"checker_restricted_{id}_{channel}")
    
    #skip if restriced or checker restriced
    if(restricted_user is not None or checker_restricted is not None):
        return None

    #*****ROUTE STATE*****
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria, router_instr_criteria.router_instructions)
    print(route_results)  
    route_result: str = route_results[0]
 
    #******ROUTE TO BRANCH******
    bf.route_to_branch(route_result, state, id, channel)

