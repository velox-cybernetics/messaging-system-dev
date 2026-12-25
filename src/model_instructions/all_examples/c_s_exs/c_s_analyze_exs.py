#*****ANALYZER EXAMPLES*****
#commercial vehicle wrap, c_s_0
c_s_0_analyzer_example: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "can you guys put my plumbing companys name and number on two vans?"}, "message_history": {}}
    True
    Why: company info going on work vans is a commercial vehicle wrap

"""

#vinyl wrap removal, c_s_1
c_s_1_analyzer_example: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "got an old matte wrap on my charger thats peeling, can yall take it off?"}, "message_history": {}}
    True
    Why: wants the vinyl wrap that is on the vehicle now taken off

"""

#multi color vinyl wrap, c_s_2
c_s_2_analyzer_example: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much for a two tone wrap on my bronco, black on top and green on the bottom?"}, "message_history": {}}
    True
    Why: a wrap in two main colors, with no company info on it

"""

#multi color colored ppf, c_s_3
c_s_3_analyzer_example: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "do you do colored ppf with the roof and hood in black and the rest in grey? its for my m3"}, "message_history": {}}
    True
    Why: colored PPF in two main colors, not one single color

"""


#*****EXAMPLE PICKER*****
def c_s_analyzer_examples(n: int) -> str:
    if(n == 0):
        return c_s_0_analyzer_example
    elif(n == 1):
        return c_s_1_analyzer_example
    elif(n == 2):
        return c_s_2_analyzer_example
    elif(n == 3):
        return c_s_3_analyzer_example
    else:
        return ""
