#*****ENFORCE EXAMPLES*****
#rule 0, the reply promising a date or a time
b_0_enforcer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "yeah lets do it, can I bring it in friday morning?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "Yeah Friday morning works, we'll see you then."
    True
    Why: agrees to the day they asked for, and only the owner sets that

"""


#*****EXAMPLE PICKER*****
#hands back the enforcer examples for rule n, nothing when it has none
def b_enforcer_examples(n: int) -> str:
    if(n == 0):
        return b_0_enforcer_examples
    else:
        return ""
