#*****GENERATOR EXAMPLES*****
#they sent the pics, last reply before the chat gets taken over, so no question in it
acknowledge_restrict_hil_prompt_exs: str = """
    Ex 1:
    State = {"current_user_message": {"user_media": {"media_element_0": {"media_description": "white ford transit cargo van with a high roof, seen from the driver side in a driveway, clean paint with no lettering on it"}}, "user_text": "here you go, want the logo on both sides"}, "message_history": {"user_message_0": "how much to put my company logo on my work van?", "system_response_0": "Good afternoon, yeah we can do that, anything from decals on the doors up to a full wrap. The price comes down to the size of the van and how much of it you want covered, so can you send me a picture of it?"}}
    Reply = "That's a clean van, and the high roof leaves plenty of room for the logo on both sides. The owner is going to look it over and text you back right here with a price."
"""

#they wrote back with no pic, so it asks again, never with the same words
acknowledge_reask_prompt_exs: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "its a 2019 transit, cant you just give me a ballpark?"}, "message_history": {"user_message_0": "how much to put my company logo on my work van?", "system_response_0": "Good afternoon, yeah we can do that, anything from decals on the doors up to a full wrap. The price comes down to the size of the van and how much of it you want covered, so can you send me a picture of it?"}}
    Reply = "The Transit comes in a few different sizes, so any number I throw out now would probably be off, and I'd rather get you the right one. Even a quick phone picture of the side of it works, could you snap one for me?"
"""

#first time they bring up a custom job, the date is in the state so the good morning makes sense
acknowledge_ask_exs: str = """
    Ex 1:
    State = {"current_date_time": "Tuesday, December 22, 2026 at 10:14 AM", "current_user_message": {"user_text": "hey how much to put my landscaping companys logo on my truck?"}, "message_history": {}}
    Reply = "Good morning, yeah we can do that, anything from decals on the doors up to a full wrap. The price comes down to the size of the truck and how much of it you want covered, so can you send me a picture of it?"
"""


#*****EXAMPLE PICKER*****
def c_s_prompt_examples(prompt_code: str) -> str:
    if(prompt_code == "arh"):
        return acknowledge_restrict_hil_prompt_exs
    elif(prompt_code == "ar"):
        return acknowledge_reask_prompt_exs
    elif(prompt_code == "aa"):
        return acknowledge_ask_exs 
    else:
        return ""
