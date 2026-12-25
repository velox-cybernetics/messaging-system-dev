#*****GENERATOR EXAMPLES*****
#ex 1 is the first time they step away, ex 2 is them answering what they are comparing
d_generator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "ok cool, gonna check a couple other shops first"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Reply = "Yeah for sure, take your time. What exactly are you comparing, the price, the warranty or the quality of the work?"

    Ex 2:
    State = {"current_user_message": {"user_text": "mostly the warranty"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?", "user_message_1": "ok cool, gonna check a couple other shops first", "system_response_1": "Yeah for sure, take your time. What exactly are you comparing, the price, the warranty or the quality of the work?"}}
    Reply = "The tint has a lifetime warranty on the install, so if it ever peels, bubbles or fades you're covered. Look around all you need, and just text us whenever you're ready."
"""


#*****REGENERATOR EXAMPLES*****
#only the flagged words go, every other word stays put
d_regenerator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "mostly the warranty"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?", "user_message_1": "ok cool, gonna check a couple other shops first", "system_response_1": "Yeah for sure, take your time. What exactly are you comparing, the price, the warranty or the quality of the work?"}}
    RESPONSE_THAT_WAS_FLAGGED = "The tint has a lifetime warranty on the install, so if it ever peels, bubbles or fades you're covered. What else are you comparing?"
    REASON_VIOLATED = "Is the current reply REPEATING a question the business already asked?"
    Fixed = "The tint has a lifetime warranty on the install, so if it ever peels, bubbles or fades you're covered."
    Why: what they are comparing was already asked, so it comes out and no question takes its place

    Ex 2:
    State = {"current_user_message": {"user_text": "ok let me think about it"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Yeah take your time, we have Thursday at 10am open if you want to bring it in. What exactly are you deciding on, the price, the color or the warranty?"
    REASON_VIOLATED = "Is the current reply GIVING a booking date, or trying to get them booked?"
    Fixed = "Yeah take your time. What exactly are you deciding on, the price, the color or the warranty?"
    Why: only the day and time come out, the question was never asked before so it stays

"""
