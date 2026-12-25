from src.model_instructions.all_examples.b_exs import b_enforce_exs as b_exs


#*****ENFORCER INSTRUCTIONS*****
#the reply promising a date or a time, only the owner gets to do that
b_enforcer_instr_0: str = f"""
    Is the current reply PROMISING a date or a time?

    # What counts
    - The reply offers, confirms or agrees to a day, a time or an open spot to bring the vehicle in
    - The reply says the job is booked, confirmed or on the schedule already
    - The reply says when the vehicle will be ready, or when the owner gets back to them, even just soon or today
    - Saying the owner will set up or go over the day with them does not count, even when it names the day they asked for, as long as it does not agree to it
    - Saying the business hours or how long the job takes does not count

    # Examples
    {b_exs.b_enforcer_examples(0)}
"""

#every rule the reply gets checked against before it goes out
b_enforcer_instructions: list[str] = [b_enforcer_instr_0]
