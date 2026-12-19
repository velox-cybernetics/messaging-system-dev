from src.instructions import router_instr_criteria 

import messaging_system as ms

BUSINESS_TZ: str = "America/Los_Angeles"

def run_system(messaging_batch: list, channel: str, id: str) -> None:

    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)
    
    #debug prints
    print(state)
    
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria(), router_instr_criteria.router_instructions())
    
    print(route_results)

    

    



