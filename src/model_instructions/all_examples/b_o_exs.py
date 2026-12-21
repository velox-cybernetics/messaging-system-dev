#*****GENERATOR EXAMPLES*****
#a guide for tone and shape, what the reply says comes from the business info and DETAILS
b_o_generator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "is there somewhere I can wait while you guys work on it?"}, "message_history": {}}
    Reply = "Yeah, we have a waiting area with comfy seats and coffee, you are welcome to hang out while we work on it."

    Ex 2:
    State = {"current_user_message": {"user_text": "do you guys do financing?"}, "message_history": {}}
    Reply = "We do, financing goes through Affirm, and we take all the usual payment methods too."

    Ex 3:
    State = {"current_user_message": {"user_text": "how long have yall been around?"}, "message_history": {}}
    Reply = "We have been doing this since 2012."

    Ex 4:
    State = {"current_user_message": {"user_text": "do you take cards?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Reply = "Yep, we take all payment methods, and Affirm if you want to finance it."

    Ex 5:
    State = {"current_user_message": {"user_text": "cool, can i wait there or do i have to drop it off?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?", "user_message_1": "how long does it take?", "system_response_1": "About 3 to 5 days for the full wrap."}}
    Reply = "For a wrap that takes a few days you would drop it off, but for shorter jobs our waiting area has seats and coffee."

    Ex 6:
    State = {"current_user_message": {"user_text": "aceptan financiamiento?"}, "message_history": {}}
    Reply = "Sí, el financiamiento es por Affirm, y aceptamos todos los métodos de pago."
"""
