#*****ROUTER EXAMPLES*****
#about two per branch, states cut down to just the messages since thats what jev routes on
def routing_examples() -> str:
    return """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    Route = s_p
    Why: asks the price of window tint, an FSA service, on a vehicle its standards cover

    Ex 2:
    State = {"current_user_message": {"user_text": "2022 tacoma"}, "message_history": {"user_message_0": "how much for a wrap?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    Route = s_p
    Why: a short reply answering what the business asked while putting a vinyl wrap quote together

    Ex 3:
    State = {"current_user_message": {"user_text": "can i get my camry tinted this sat?"}, "message_history": {}}
    Route = s_p
    Why: wants to book window tint before the business gave a price, so it gets priced first

    Ex 4:
    State = {"current_user_message": {"user_text": "thats kinda steep, can you do 250?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Route = s_p
    Why: asks for a better price on an FSA job without turning it down

    Ex 5:
    State = {"current_user_message": {"user_text": "where are you guys located? and how much for clear ppf on the full front of a model 3"}, "message_history": {}}
    Route = s_p
    Why: asks about an FSA service and the business in the same message, the service reply covers both

    Ex 6:
    State = {"current_user_message": {"user_text": "yeah lets do it"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Route = b
    Why: a clear yes to getting the quoted FSA job on the schedule

    Ex 7:
    State = {"current_user_message": {"user_text": "what days do you have open next week?"}, "message_history": {"user_message_0": "how much for ppf on the full front of my x5?", "system_response_0": "The full front on the X5 is $1999, that covers the bumper, hood, fenders, mirrors and headlights. Want to get it on the schedule?"}}
    Route = b
    Why: asks what days are open for an FSA job the business already quoted

    Ex 8:
    State = {"current_user_message": {"user_text": "how much to put my company logo and number on my work van?"}, "message_history": {}}
    Route = c_s
    Why: business info on a vehicle is a commercial wrap, a NON-FSA service

    Ex 9:
    State = {"current_user_message": {"user_text": "can I get colored ppf on just my hood?"}, "message_history": {}}
    Route = c_s
    Why: colored PPF on one part is outside its standards, which only cover the full vehicle

    Ex 10:
    State = {"current_user_message": {"user_text": "can you take my old wrap off and do a new one in gloss white?"}, "message_history": {}}
    Route = c_s
    Why: wrap removal is a NON-FSA service, so the message goes here even with an FSA wrap next to it

    Ex 11:
    State = {"current_user_message": {"user_media": {"media_element_0": {"media_description": "a photo of a white ford transit van, side view"}}, "user_text": ""}, "message_history": {"user_message_0": "can you guys put my logo on 3 work vans?", "system_response_0": "Yeah we can, can you send a pic of the vans?"}}
    Route = c_s
    Why: media with no text goes with the last reply from the business, which asked for pics of a commercial wrap

    Ex 12:
    State = {"current_user_message": {"user_text": "is there somewhere I can wait while you guys work on it?"}, "message_history": {}}
    Route = b_o
    Why: asks about the business itself, the waiting area is in the general business info

    Ex 13:
    State = {"current_user_message": {"user_text": "ok cool, gonna talk it over with my wife and get back to you"}, "message_history": {"user_message_0": "how much for a wrap on my 2021 tahoe?", "system_response_0": "A full wrap on the Tahoe is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    Route = d
    Why: steps away to talk it over, with nothing turned down and nothing asked

    Ex 14:
    State = {"current_user_message": {"user_text": "found someone cheaper, thanks anyway"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Route = n_i
    Why: going with someone cheaper turns the job down

    Ex 15:
    State = {"current_user_message": {"user_text": "hey whats up"}, "message_history": {}}
    Route = g_t
    Why: a greeting on its own, nothing about a service, the business, booking or a problem

    Ex 16:
    State = {"current_user_message": {"user_text": "the tint you did last week is already bubbling, I want my money back"}, "message_history": {}}
    Route = e
    Why: a complaint about work already done and a refund, only a person can sort that out

    Ex 17:
    State = {"current_user_message": {"user_text": "I called twice yesterday and nobody called me back"}, "message_history": {}}
    Route = e
    Why: already called and nobody called back is a complaint, not an ask to call

    Ex 18:
    State = {"current_user_message": {"user_text": "can I just call you guys? easier to explain over the phone"}, "message_history": {}}
    Route = c_o
    Why: wants to talk to someone at the business instead of texting

    Ex 19:
    State = {"current_user_message": {"user_text": "yes, can you give me a call to set it up?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Route = c_o
    Why: wants a call to book it, and contact owner comes before booking
    """
