from src.model_instructions.all_examples.d_exs import d_enforce_exs as d_exs


#*****ENFORCER INSTRUCTIONS*****
#the reply asking a question the business already asked, like what they are deciding on
d_enforcer_instr_0: str = f"""
    Is the current reply REPEATING a question the business already asked?

    # What counts
    - The reply asks the same question a system_response in message_history already asked
    - Asking what they are deciding on, comparing or waiting on is the same question no matter how it is worded
    - A question no system_response asked before does not count, and neither does a reply with no question in it

    # Examples
    {d_exs.d_enforcer_examples(0)}
"""

#the reply trying to book someone who is still deciding
d_enforcer_instr_1: str = f"""
    Is the current reply GIVING a booking date, or trying to get them booked?

    # What counts
    - The reply offers or agrees to a day, a time or an open spot to bring the vehicle in
    - The reply asks them to book, to get on the schedule or when they want to come in
    - Saying the business hours, how long a job takes, or to text back whenever they are ready does not count

    # Examples
    {d_exs.d_enforcer_examples(1)}
"""

#every rule the reply gets checked against before it goes out
d_enforcer_instructions: list[str] = [d_enforcer_instr_0, d_enforcer_instr_1]
