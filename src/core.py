import messaging_system as ms

#router
from src.model_instructions.route_analyze_enforce import router_instr_criteria

#s_p branch
from src.model_instructions.route_analyze_enforce import s_p_instr_criteria
from src.model_instructions.system_prompts import s_p_prompts


#b_o branch 
from src.model_instructions.system_prompts import b_o_prompts
from src.model_instructions import shared

#c_s branch 
from src.model_instructions.route_analyze_enforce import c_s_instr_criteria
from src.model_instructions.system_prompts import c_s_prompts


#GLOBALS
BUSINESS_TZ: str = "America/Los_Angeles"
S_P_DETAILS_PATH: str = "business_information/s_p_details.json" 
C_S_DETAILS_PATH: str = "business_information/c_s_details.json"

#PARAMETERS
model_parameters: dict = {
            "analyzer_confidence_threshold": 0.65,
            "generator_max_tokens": 22000,
            "generator_effort_level": "high",
            "regenerator_max_tokens": 32000,
            "regenerator_effort_level": "high",
            "enforcer_confidence_threshold": 0.7
}

def the_system(messaging_batch: list, channel: str, id: str) -> None:
    #form the state
    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)
    
    #route the state
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria, router_instr_criteria.router_instructions)
    print(route_results)
    
    #route result to branch and send reply
    route_result: str = route_results[0]
    if(route_result == "s_p"):
        model_parameters["enforcer_confidence_threshold"] = 0.65

        system_reply: str = ms.fsa_branches.analyze_gen_enforce(state, s_p_instr_criteria.s_p_analyzer_instructions, s_p_instr_criteria.s_p_analyzer_criteria, 
                                                                s_p_prompts.s_p_system_prompts, s_p_instr_criteria.s_p_enforcer_instructions, S_P_DETAILS_PATH, "s_p",
                                                                model_parameters, True, id)
        ms.send_reply(system_reply, id, channel) 

    elif(route_result == "b_o"):
        system_reply: str = ms.fsa_branches.gen(state, b_o_prompts.b_o_system_prompts, shared.general_business_info, model_parameters, False)
        ms.send_reply(system_reply, id, channel) 

    elif(route_result == "c_s"):
        system_reply: str = ms.non_fsa_branches.pics_analyze_gen(state, c_s_instr_criteria.c_s_analyzer_instructions, c_s_instr_criteria.c_s_analyzer_criteria, 
                                                                 c_s_prompts.c_s_system_prompts, C_S_DETAILS_PATH, False, "c_s", channel, id, model_parameters) 
        ms.send_reply(system_reply, id, channel) 

    elif(route_result == "g_t"):

