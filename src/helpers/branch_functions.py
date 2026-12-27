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


#testing site
from src.helpers import test_site

#******DETAILS PATH******
S_P_DETAILS_PATH: str = "business_information/s_p_details.json" 
C_S_DETAILS_PATH: str = "business_information/c_s_details.json"

#******PARAMETERS FOR MODELS******
model_parameters: dict = {
            "analyzer_confidence_threshold": 0.65,
            "generator_max_tokens": 22000,
            "generator_effort_level": "high",
            "regenerator_max_tokens": 32000,
            "regenerator_effort_level": "high",
            "enforcer_confidence_threshold": 0.7
}


#*****RE-USED BRANCHES*****
def service_pricing_branch(state: dict, id: str, channel: str) -> None:
    model_parameters["enforcer_confidence_threshold"] = 0.65

    s_p_results: tuple[str, list[str], str, tuple[bool, str]] = ms.fsa_branches.analyze_gen_enforce(state, s_p_instr_criteria.s_p_analyzer_instructions, s_p_instr_criteria.s_p_analyzer_criteria,
                                                                                                    s_p_prompts.s_p_system_prompts, s_p_instr_criteria.s_p_enforcer_instructions, S_P_DETAILS_PATH, "s_p",
                                                                                                    model_parameters, True, id)
    s_p_enforcer_result: bool = s_p_results[3][0]

    if(s_p_enforcer_result):
        system_reply: str = s_p_results[2]
        ms.send_reply(system_reply, id, channel)
    else:
        system_reply: str = s_p_results[0]
        ms.send_reply(system_reply, id, channel)

    #if checker restriced it, ensure history consistent
    if(system_reply == "checker_restricted"):
        ms.redis_log.redis_write_msg(f"system_response_{id}", "")

    test_site.send_info(id, channel, "s_p", s_p_results[1], s_p_results[0], s_p_results[2], s_p_results[3])

def business_operation_branch(state: dict, id: str, channel: str) -> None:
    b_o_results: tuple[str, str, tuple[bool, str]] = ms.fsa_branches.gen(state, b_o_prompts.b_o_system_prompts, shared.general_business_info, 
                                                                         model_parameters, False) 
    system_reply: str = b_o_results[0]

    ms.send_reply(system_reply, id, channel) 
    test_site.send_info(id, channel, "b_o", [], b_o_results[0], b_o_results[1], b_o_results[2])

def general_text_branch(state: dict, id: str, channel: str) -> None:
    g_t_results: tuple[str, str, tuple[bool, str]] = ms.fsa_branches.gen(state, g_t_prompts.g_t_system_prompts, shared.general_business_info, model_parameters, False)
    system_reply: str = g_t_results[0]

    ms.send_reply(system_reply, id, channel) 
    test_site.send_info(id, channel, "g_t", [], g_t_results[0], g_t_results[1], g_t_results[2])




def route_to_branch(route_result: str, state: dict, id: str, channel: str) -> None:
    #******FSA BRANCHES******
    #services and pricing
    if(route_result == "s_p"):
        service_pricing_branch(state, id, channel)

    #business ops
    elif(route_result == "b_o"):
        business_operation_branch(state, id, channel )

    #deciding
    elif(route_result == "d"):
        model_parameters["enforcer_confidence_threshold"] = 0.65

        #they compare price, quality, warranty and hours, so it gets every service plus the business info
        with open(S_P_DETAILS_PATH, "r") as s_p_details_file:
            s_p_details: dict = json.load(s_p_details_file)

        with open(C_S_DETAILS_PATH, "r") as c_s_details_file:
            c_s_details: dict = json.load(c_s_details_file)

        d_details: dict = {"business_info": shared.general_business_info, "services": s_p_details, "custom_services": c_s_details}

        d_results: tuple[str, str, tuple[bool, str]] = ms.fsa_branches.gen(state, d_prompts.d_system_prompts, d_details, model_parameters, True, d_instr_criteria.d_enforcer_instructions)

        system_reply: str = d_results[0]

        #flagged by the enforcer, so the regen one goes out
        if(d_results[2][0]):
            system_reply = d_results[1]

        ms.send_reply(system_reply, id, channel) 

        test_site.send_info(id, channel, "d", [], d_results[0], d_results[1], d_results[2])
    
    #not interested
    elif(route_result == "n_i"):
        n_i_results: tuple[str, str, tuple[bool, str]] = ms.fsa_branches.gen(state, n_i_prompts.n_i_system_prompts, shared.general_business_info, model_parameters, False)

        system_reply: str = n_i_results[0]
        ms.send_reply(system_reply, id, channel) 

        test_site.send_info(id, channel, "n_i", [], n_i_results[0], n_i_results[1], n_i_results[2])
     
    #general text
    elif(route_result == "g_t"):
        general_text_branch(state, id, channel)

    #end of convo, stay silent 
    elif(route_result == "closing_statement"):
        print(f"closing_statements for {id}. Skipping response")
        ms.redis_log.redis_write_msg(f"system_response_{id}", "")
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

        b_results: tuple[str, str, tuple[bool, str]] = ms.non_fsa_branches.gen_restrict(state, b_details, b_prompts.b_system_prompts, id, model_parameters, True, b_instr_criteria.b_enforcer_instructions)

        system_reply: str = b_results[0]

        #flagged by the enforcer, so the regen one goes out
        if(b_results[2][0]):
            system_reply = b_results[1]

        ms.send_reply(system_reply, id, channel) 

        test_site.send_info(id, channel, "b", [], b_results[0], b_results[1], b_results[2])

    #custom services
    elif(route_result == "c_s"):
        c_s_results: tuple[str, list[str]] = ms.non_fsa_branches.pics_analyze_gen(state, c_s_instr_criteria.c_s_analyzer_instructions, c_s_instr_criteria.c_s_analyzer_criteria, 
                                                                                  c_s_prompts.c_s_system_prompts, C_S_DETAILS_PATH, False, "c_s", channel, id, model_parameters) 

        system_reply: str = c_s_results[0]
        ms.send_reply(system_reply, id, channel) 

        #no enforcer on this branch, so nothing ever gets flagged
        test_site.send_info(id, channel, "c_s", c_s_results[1], c_s_results[0], "", (False, ""))

    #esclation 
    elif(route_result == "e"):
        e_results: tuple[str, str, tuple[bool, str]] = ms.non_fsa_branches.gen_restrict(state, shared.general_business_info, e_prompts.e_system_prompts, id, model_parameters, False)

        system_reply: str = e_results[0]
        ms.send_reply(system_reply, id, channel) 

        test_site.send_info(id, channel, "e", [], e_results[0], e_results[1], e_results[2])

    #contact owner 
    else:
        c_o_results: tuple[str, str, tuple[bool, str]] = ms.non_fsa_branches.gen_restrict(state, shared.general_business_info, c_o_prompts.c_o_system_prompts, id, model_parameters, False)

        system_reply: str = c_o_results[0]
        ms.send_reply(system_reply, id, channel) 

        test_site.send_info(id, channel, "c_o", [], c_o_results[0], c_o_results[1], c_o_results[2])



#******STATE CHECKS******
def restricted_check(messaging_batch: list, id: str, channel: str, bizz_tz: str) -> None:
    #******STATE CHECK******
    restricted_user: str | None = ms.redis_log.read_value(f"restricted_{id}")
        
    #RESTRICED CHECK
    if(restricted_user is not None):   
        #restriced router
        state: dict = ms.state_create(messaging_batch, channel, id, bizz_tz)    
        restricted_route_results: tuple = ms.restricted_router(state, id, channel, router_instr_criteria.restricted_router_criteria, router_instr_criteria.restriced_router_instructions)
        print(restricted_route_results)  

        route_result: str = restricted_route_results[0]
        route_confidence: float = restricted_route_results[1]
        
        if(route_confidence > 0.65):
            if(route_result == "s_p"):
                service_pricing_branch(state, id, channel)
            elif(route_result == "b_o"):
                business_operation_branch(state, id, channel)
            else:
                general_text_branch(state, id, channel)
        else:
            ms.redis_log.redis_write_msg(f"system_response_{id}", "")#write val to ensure consistent message history
            ms.redis_log.delete_value(f"pending_state_{id}")
            return None

        return None


def checker_check(messaging_batch: list, id: str, channel: str, bizz_tz: str) -> None:
    #******STATE CHECK******
    checker_restricted: str | None = ms.redis_log.read_value(f"checker_restricted_{id}")
         
    #CHECKER RESTRICTED CHECK
    if(checker_restricted is not None):
        system_response: str | None = ms.redis_log.read_value(f"response_for_{id}")
        #if there is a response in the system_response log, then send that, and unrestrict
        if(system_response is not None):
            ms.state_create(messaging_batch, channel, id, bizz_tz)#create state to keep msg_history consistent
            ms.redis_log.delete_value(f"checker_restricted_{id}")#remove user from the checker_restricted state
            
            #send reply and remove response sent 
            ms.send_reply(system_response, id, channel)
            ms.redis_log.delete_value(f"response_for_{id}")

            return None
        #if no response in there notify the dev user messaged in again
        else:
            print(f"User {id} is in checker_restricted state, and waiting on response plus system update, skipping")#notify

            ms.state_create(messaging_batch, channel, id, bizz_tz)#create state to keep msg_history consistent
            ms.redis_log.redis_write_msg(f"system_response_{id}", "")#write a empty msg for a consistent msg_history
            
            ms.redis_log.delete_value(f"pending_state_{id}")
            ms.dev_send_discord(f"{id} still needs response and update!", id)#send dev hil 
            return None 
def spam_check(messaging_batch: list, id: str, channel: str) -> None: 
    #*****SPAM CHECK******
    user_msg: dict = ms.user_message_create(messaging_batch, channel, id) or {}
    user_text: str = user_msg.get("user_text") or ""
    is_spam: bool = ms.spam_checker(user_text)
    if(is_spam):
        return None #skip
