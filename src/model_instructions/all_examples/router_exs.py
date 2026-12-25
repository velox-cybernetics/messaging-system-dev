#*****ROUTER EXAMPLES*****

def routing_examples() -> str:
    return """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    Route = s_p
    Why: asks the price of window tint, an FSA service, on a vehicle its standards cover

    Ex 2:
    State = {"current_user_message": {"user_text": "yeah lets do it"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Route = b
    Why: a clear yes to getting the quoted FSA job on the schedule

    Ex 3:
    State = {"current_user_message": {"user_text": "how much to put my company logo and number on my work van?"}, "message_history": {}}
    Route = c_s
    Why: business info on a vehicle is a commercial wrap, a NON-FSA service

    Ex 4:
    State = {"current_user_message": {"user_text": "is there somewhere I can wait while you guys work on it?"}, "message_history": {}}
    Route = b_o
    Why: asks about the business itself, the waiting area is in the general business info

    Ex 5:
    State = {"current_user_message": {"user_text": "ok cool, gonna talk it over with my wife and get back to you"}, "message_history": {"user_message_0": "how much for a wrap on my 2021 tahoe?", "system_response_0": "A full wrap on the Tahoe is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    Route = d
    Why: steps away to talk it over, with nothing turned down and nothing asked

    Ex 6:
    State = {"current_user_message": {"user_text": "found someone cheaper, thanks anyway"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Route = n_i
    Why: going with someone cheaper turns the job down

    Ex 7:
    State = {"current_user_message": {"user_text": "hey whats up"}, "message_history": {}}
    Route = g_t
    Why: a greeting on its own, nothing about a service, the business, booking or a problem

    Ex 8:
    State = {"current_user_message": {"user_text": "the tint you did last week is already bubbling, I want my money back"}, "message_history": {}}
    Route = e
    Why: a complaint about work already done and a refund, only a person can sort that out

    Ex 9:
    State = {"current_user_message": {"user_text": "can I just call you guys? easier to explain over the phone"}, "message_history": {}}
    Route = c_o
    Why: wants to talk to someone at the business instead of texting

    Ex 10:
    State = {"current_user_message": {"user_text": "sounds good man, thanks"}, "message_history": {"user_message_0": "what time do you guys close today?", "system_response_0": "We close at 6 today, so you have time to swing by."}}
    Route = closing_statement
    Why: wraps up the conversation after getting the answer, with nothing asked and no question from the business left to answer
    """
