import messaging_system as ms

#router
from src.model_instructions.route_analyze_enforce import router_instr_criteria

#s_p branch
from src.model_instructions.route_analyze_enforce import s_p_instr_criteria
from src.model_instructions.system_prompts import s_p_prompts

#b_o branch 
from src.model_instructions.system_prompts import b_o_prompts


BUSINESS_TZ: str = "America/Los_Angeles"
S_P_DETAILS_PATH: str = "business_information/s_p_details.json" 
B_O_DETAILS_PATH: str = "business_information/b_o_details.json" 

def run_system(messaging_batch: list, channel: str, id: str) -> None:

    #form the state
    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)
    
    #route the state
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria, router_instr_criteria.router_instructions)
    print(route_results)
    
    #route result to branch and send reply
    route_result: str = route_results[0]
    if(route_result == "s_p"):
        system_reply: str = ms.s_p_branch.services_prices_branch(id, state, s_p_instr_criteria.s_p_analyzer_instructions, 
                                                                 s_p_instr_criteria.s_p_analyzer_criteria,s_p_prompts.s_p_gen_prompts,
                                                                 s_p_instr_criteria.s_p_enforcer_instructions, S_P_DETAILS_PATH) 
        ms.send_reply(system_reply, id, channel) 
        print(f"SYSTEM_SENT:\n{system_reply}")

    elif(route_result == "b_o"):
        system_reply: str = ms.b_o_branch.business_operations_branch(state, b_o_prompts.b_o_generator_prompt, B_O_DETAILS_PATH) 

        ms.send_reply(system_reply, id, channel) 
        print(f"SYSTEM_SENT:\n{system_reply}")

    elif(route_result == "c_s"):
        ms.send_reply("c_s not supported yet", id, channel)





