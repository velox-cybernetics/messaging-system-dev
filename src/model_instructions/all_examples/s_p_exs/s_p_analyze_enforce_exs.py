

#window tint, s_p_0
s_p_0_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "do you guys do ceramic tint?"}, "message_history": {}}
    True
    Why: asks whether the business does window tint

"""

#vinyl wrap, s_p_1
s_p_1_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to wrap my 2022 tacoma in satin black?"}, "message_history": {}}
    True
    Why: asks the price of a vinyl wrap

"""

#clear ppf, s_p_2
s_p_2_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much for clear bra on the front of my model 3?"}, "message_history": {}}
    True
    Why: clear bra is clear PPF

"""

#colored ppf, s_p_3
s_p_3_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much for colored ppf on my 2024 tahoe?"}, "message_history": {}}
    True
    Why: asks the price of colored PPF

"""

#ceramic coating, s_p_4
s_p_4_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to get my 2021 camry ceramic coated?"}, "message_history": {}}
    True
    Why: asks the price of ceramic coating

"""

def s_p_analyzer_criteria_examples(n: int) -> str:
    if(n == 0):
        return s_p_0_analyzer_examples
    elif(n == 1):
        return s_p_1_analyzer_examples
    elif(n == 2):
        return s_p_2_analyzer_examples
    elif(n == 3):
        return s_p_3_analyzer_examples
    elif(n == 4):
        return s_p_4_analyzer_examples
    else:
        return ""






#*****ENFORCE EXAMPLES*****
#rule 0, the reply asking a question the business already asked
s_p_0_enforcer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "About 3 to 5 days for the full wrap. Want to get it on the schedule?"
    True
    Why: system_response_0 already asked this exact question

"""

#hands back the enforcer examples for rule n, nothing when it has none
def s_p_enforcer_examples(n: int) -> str:
    if(n == 0):
        return s_p_0_enforcer_examples
    else:
        return ""





