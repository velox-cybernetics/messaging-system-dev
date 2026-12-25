import messaging_system as ms
import json

#router
from src.model_instructions.route_analyze_enforce import router_instr_criteria

#s_p branch
from src.model_instructions.route_analyze_enforce import s_p_instr_criteria
from src.model_instructions.system_prompts import s_p_prompts

#b_o branch 
from src.model_instructions.system_prompts import b_o_prompts
from src.model_instructions import shared

#d branch
from src.model_instructions.route_analyze_enforce import d_instr_criteria
from src.model_instructions.system_prompts import d_prompts

#n_i branch
from src.model_instructions.system_prompts import n_i_prompts

#g_t branch
from src.model_instructions.system_prompts import g_t_prompts

#b branch
from src.model_instructions.route_analyze_enforce import b_instr_criteria
from src.model_instructions.system_prompts import b_prompts

#c_s branch 
from src.model_instructions.route_analyze_enforce import c_s_instr_criteria
from src.model_instructions.system_prompts import c_s_prompts

#e branch
from src.model_instructions.system_prompts import e_prompts

#c_o branch
from src.model_instructions.system_prompts import c_o_prompts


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
    
    #******STATE CHECK******
    restricted_user: str | None = ms.redis_log.read_value(f"restricted_{id}")
    checker_restricted: str | None = ms.redis_log.read_value(f"checker_restricted_{id}")

    if(restricted_user is not None):
        print(f"User {id} is restricted, skipping")
        return None
    if(checker_restricted is not None):
        system_response: str | None = ms.redis_log.read_value(f"response_for_{id}")

        #if response for system to send, then send reply and unsrestrict 
        #this also assumes that the info in system has been updated
        if(system_response is not None):
            #send reply, unsrestrict
            pass

        #if not, then send div hil on discord of the new message, to hurry up, with updating info and writing reply
        else:
            #send dev hil on discord
            print(f"User {id} is in checker_restricted state, and waiting on response plus system update, skipping")
            return None 
     
    #******FORM STATE******
    state: dict = ms.state_create(messaging_batch, channel, id, BUSINESS_TZ)    
    print(state)

    #*****ROUTE STATE*****
    route_results: tuple = ms.router(state, id, channel, router_instr_criteria.router_criteria, router_instr_criteria.router_instructions)
    print(route_results)  
    route_result: str = route_results[0]
     
    
    #******FSA BRANCHES******
    #services and pricing
    if(route_result == "s_p"):
        model_parameters["enforcer_confidence_threshold"] = 0.65

        system_reply: str = ms.fsa_branches.analyze_gen_enforce(state, s_p_instr_criteria.s_p_analyzer_instructions, s_p_instr_criteria.s_p_analyzer_criteria, 
                                                                s_p_prompts.s_p_system_prompts, s_p_instr_criteria.s_p_enforcer_instructions, S_P_DETAILS_PATH, "s_p",
                                                                model_parameters, True, id)
        ms.send_reply(system_reply, id, channel) 

    #business ops
    elif(route_result == "b_o"):
        system_reply: str = ms.fsa_branches.gen(state, b_o_prompts.b_o_system_prompts, shared.general_business_info, model_parameters, False)
        ms.send_reply(system_reply, id, channel) 

    #deciding
    elif(route_result == "d"):
        model_parameters["enforcer_confidence_threshold"] = 0.65

        #they compare price, quality, warranty and hours, so it gets every service plus the business info
        with open(S_P_DETAILS_PATH, "r") as s_p_details_file:
            s_p_details: dict = json.load(s_p_details_file)

        with open(C_S_DETAILS_PATH, "r") as c_s_details_file:
            c_s_details: dict = json.load(c_s_details_file)

        d_details: dict = {"business_info": shared.general_business_info, "services": s_p_details, "custom_services": c_s_details}

        system_reply: str = ms.fsa_branches.gen(state, d_prompts.d_system_prompts, d_details, model_parameters, True, d_instr_criteria.d_enforcer_instructions)
        ms.send_reply(system_reply, id, channel) 
    
    #not interested
    elif(route_result == "n_i"):
        system_reply: str = ms.fsa_branches.gen(state, n_i_prompts.n_i_system_prompts, shared.general_business_info, model_parameters, False)
        ms.send_reply(system_reply, id, channel) 
     
    #general text
    elif(route_result == "g_t"):
        system_reply: str = ms.fsa_branches.gen(state, g_t_prompts.g_t_system_prompts, shared.general_business_info, model_parameters, False)
        ms.send_reply(system_reply, id, channel) 
    
    #end of convo, stay silent 
    elif(route_result == "closing_statement"):
        print(f"closing_statements for {id}. Skipping response")
        ms.redis_log.delete_value(f"pending_state_{id}")
        return None
    
    #******NON-FSA BRANCHES*****
    #booking
    elif(route_result == "b"):
        model_parameters["enforcer_confidence_threshold"] = 0.65

        #they can still ask about the job while booking it, so it gets the services plus the business info
        with open(S_P_DETAILS_PATH, "r") as s_p_details_file:
            s_p_details: dict = json.load(s_p_details_file)

        b_details: dict = {"business_info": shared.general_business_info, "services": s_p_details}

        system_reply: str = ms.non_fsa_branches.gen_restrict(state, b_details, b_prompts.b_system_prompts, id, model_parameters, True, b_instr_criteria.b_enforcer_instructions)
        ms.send_reply(system_reply, id, channel) 

    #custom services
    elif(route_result == "c_s"):
        system_reply: str = ms.non_fsa_branches.pics_analyze_gen(state, c_s_instr_criteria.c_s_analyzer_instructions, c_s_instr_criteria.c_s_analyzer_criteria, 
                                                                 c_s_prompts.c_s_system_prompts, C_S_DETAILS_PATH, False, "c_s", channel, id, model_parameters) 
        ms.send_reply(system_reply, id, channel) 

    #esclation 
    elif(route_result == "e"):
        system_reply: str = ms.non_fsa_branches.gen_restrict(state, shared.general_business_info, e_prompts.e_system_prompts, id, model_parameters, False)
        ms.send_reply(system_reply, id, channel) 

    #contact owner 
    else:
        system_reply: str = ms.non_fsa_branches.gen_restrict(state, shared.general_business_info, c_o_prompts.c_o_system_prompts, id, model_parameters, False)
        ms.send_reply(system_reply, id, channel) 

    #*****LOGS******



