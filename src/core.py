#router
from src.pr_instr_ex.instr_crit import router_instr_crit

#s_p branch
from src.pr_instr_ex.instr_crit import s_p_inst_crit
from src.pr_instr_ex.prompts import s_p_prompts

import messaging_system as ms

BUSINESS_TZ: str = "America/Los_Angeles"
S_P_DETAILS_PATH: str = "business_information/s_p_details.json" 


def run_system(messaging_batch: list, channel: str, id: str) -> None:

    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)

    route_results: tuple = ms.router(state, id, channel, router_instr_crit.router_criteria, router_instr_crit.router_instructions)
    print(route_results)
    
    route_result: str = route_results[0]

    if(route_result == "s_p"):
        system_reply: str = ms.s_p_branch.services_prices_branch(state, s_p_inst_crit.s_p_analyzer_instructions, 
                                                                 s_p_inst_crit.s_p_analyzer_criteria,s_p_prompts.s_p_gen_prompts,
                                                                 s_p_inst_crit.s_p_enforcer_instructions, S_P_DETAILS_PATH) 
        ms.send_reply(system_reply, id, channel) 


