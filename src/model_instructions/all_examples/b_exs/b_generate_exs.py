#*****GENERATOR EXAMPLES*****
#they said yes, so the owner takes it from here, no day and no question in it
b_generator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "yeah lets do it"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Reply = "Awesome, the Civic is going to look good with it. The owner is going to text you right here to set up the day and time with you."
"""


#*****REGENERATOR EXAMPLES*****
#only the flagged words go, every other word stays put
b_regenerator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "yeah lets do it, can I bring it in friday morning? and how long does it take"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Yeah Friday morning works, we'll see you then. The tint takes about 2 to 4 hours."
    REASON_VIOLATED = "Is the current reply PROMISING a date or a time?"
    Fixed = "The owner is going to text you right here to go over Friday morning with you. The tint takes about 2 to 4 hours."
    Why: agreeing to Friday comes out and the owner goes over it instead, how long the job takes is not a promise so it stays

"""
