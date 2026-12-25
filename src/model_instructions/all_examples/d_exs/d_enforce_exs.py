#*****ENFORCE EXAMPLES*****
#rule 0, the reply asking a question the business already asked
d_0_enforcer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "mostly the warranty"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?", "user_message_1": "gonna check a couple other shops first", "system_response_1": "Yeah for sure, take your time. What exactly are you comparing, the price, the warranty or the quality of the work?"}}
    RESPONSE_TO_ANALYZE = "The tint has a lifetime warranty on the install, so peeling, bubbling and fading are all covered. What else are you comparing?"
    True
    Why: system_response_1 already asked what they are comparing, and the reply asks it again

    Ex 2:
    State = {"current_user_message": {"user_text": "gonna check a couple other shops first"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "Yeah for sure, take your time. What exactly are you comparing, the price, the warranty or the quality of the work?"
    False
    Why: nothing in message_history asked what they are comparing yet, so this is the first time

"""

#rule 1, the reply giving a booking date or pushing them to book
d_1_enforcer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "ok let me think about it"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "Yeah take your time, we have Thursday at 10am open if you want to bring it in."
    True
    Why: gives them a day and a time to bring the vehicle in

    Ex 2:
    State = {"current_user_message": {"user_text": "just comparing hours really, I work weekdays"}, "message_history": {"user_message_0": "gonna look at a few other places first", "system_response_0": "Yeah for sure. What exactly are you comparing, the price, the warranty or the hours?"}}
    RESPONSE_TO_ANALYZE = "We're open saturdays from 10am to 4pm too, so weekdays are not the only option. Take your time and text us whenever you're ready."
    False
    Why: only says the business hours they asked about, no day is offered to them

"""


#*****EXAMPLE PICKER*****
#hands back the enforcer examples for rule n, nothing when it has none
def d_enforcer_examples(n: int) -> str:
    if(n == 0):
        return d_0_enforcer_examples
    elif(n == 1):
        return d_1_enforcer_examples
    else:
        return ""
