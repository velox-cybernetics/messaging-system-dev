from src.instructions import router_instr_criteria 
from src.instructions import s_p_instructions

import messaging_system as ms

BUSINESS_TZ: str = "America/Los_Angeles"

def run_system(messaging_batch: list, channel: str, id: str) -> None:

    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)

    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria(), router_instr_criteria.router_instructions()) 
    print(route_results)
    
    if(route_results[0] == "s_p"):
        system_reply: str = ms.s_p_branch.services_prices_branch(state, s_p_instructions.s_p_analyzer_instructions(), 
                                                        s_p_instructions.s_p_analyzer_criteria(), s_p_instructions.s_p_generator_prompts(),
                                                        s_p_instructions.s_p_enforcer_questions, "business_information/s_p_details.json")
        ms.send_reply(system_reply, id, channel) 

