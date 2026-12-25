
#*****GENERATOR EXAMPLES*****
#tone only, what the reply actually says comes from the details and the rules
s_p_generator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    Reply = "Tint on the Civic is $299 for all the side windows and the back glass, and it comes with a lifetime warranty on the install. Want to get it on the schedule?"

    Ex 2:
    State = {"current_user_message": {"user_text": "Thinking the 5% on sides, maybe 70% on rear Does it change the visibiltiy a lot?"}, "message_history": {"user_message_0": "Hey man what are your hours?", "system_response_0": "Good morning! We’re open Monday through Friday, 9am to 6pm, and Saturday, 10am to 4pm. We’re closed on Sundays.", "user_message_1": "Roger that, how much is a window tint?", "system_response_1": "Window tint is $299 for all the side windows and the rear window, with glass cleaning and prep included and a lifetime warranty on the install. Want to get it on the schedule?", "user_message_2": "What shades do you carry?", "system_response_2": "We carry 5%, 20%, 35%, 50% and 70% shades. The lower the number, the darker it is, and the shade doesn't change the price. Which shade are you leaning toward?"}}
    Reply = "Yeah the shades that you use pick makes quite a big of a difference. So the lower the number, the lower the intensity of  electromagnetic waves, essentially, decreasing the poynting vector. Are you wanting to get on the schedule for it?"

    Ex 3:
    State = {"current_user_message": {"user_text": "How much is a vinyl wrap?"}, "message_history": {}}
    Reply = "Good afternoon, the price of our vinyl wraps depends on the make and model of your vehicle. They all some with a 6 month warranty backed by our shop, and we are only using high quality film. What is the make and model of your vehicle?"
"""

#only the flagged words go, every other word stays put
s_p_regenerator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "About 3 to 5 days for the full wrap. Want to get it on the schedule?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "About 3 to 5 days for the full wrap."
    Why: the schedule question was already asked, so it comes out and no question takes its place

"""
