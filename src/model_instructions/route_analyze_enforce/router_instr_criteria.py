from src.model_instructions.all_examples.router_exs import routing_examples
from business_information import services_info
from src.model_instructions import shared

#*****ROUTER INSTRUCTIONS*****
router_instructions: str = f"""
    # Instructions
    Which branch does the current message from the customer belong to? Read the state, then pick the one branch whose criteria fits the current message best. The criteria for each branch say what belongs in it and what goes elsewhere, so follow those first, and only when the message still fits more than one branch use the order in how to route.

    # The business
    - General business info: {shared.general_business_info}
    - The FSA and NON-FSA services of the business are below, they decide between service and pricing (s_p), booking (b) and custom services (c_s)
    {services_info.fsa_services_note}
    {services_info.non_fsa_services_note}

    # How to read state
    - current_date_time is the local date and time of the business right now, use it to read words like today, tomorrow or this weekend
    - current_user_message is what the customer just sent and the only message being routed, user_text is their text and user_media is any photos, videos, shared posts or ads that came with it
    - Each media element has a media_description written by a model that only saw the media, never the conversation, so it says what the media shows and never what the customer wants, and a post_description, when there, is the caption of a post or ad they shared or replied to
    - message_history is the conversation so far, oldest to newest, user_message_N is what the customer sent and system_response_N is what the business replied, the highest N is the latest, and previous_conversation_summary, when there, is a summary of the earlier conversation
    - An empty message_history means this is the first message of the conversation
    - Read message_history first, then read the current message in light of it, a short reply like a yes, a no, a pick or a few words answers the last reply from the business and continues its topic
    - Customers text fast, so typos, slang and missing punctuation are normal, read every word as what they meant and route it the same as if it was typed clean

    # How to route
    - Route what the current message asks for, message_history is only there to understand it, never route an older message that was already answered
    - When the message fits more than one branch, the earliest in this order wins: contact owner (c_o), escalation (e), custom services (c_s), booking (b), service and pricing (s_p), business operations (b_o), not interested (n_i), deciding (d), closing statement (closing_statement), general text (g_t)
    - The first three need a person, so any part of the message that needs one decides the branch
    - Not interested (n_i), deciding (d), closing statement (closing_statement) and general text (g_t) only fit when nothing in the message is left for the business to answer
    - Media goes with the topic of their text and the conversation, and media with no text goes with the topic of the last reply from the business

    # Examples
    {routing_examples()}
"""

restriced_router_instructions: str = f"""
    # Instructions
    This customer is waiting on the owner, who is already taking care of their booking, custom quote, problem or call. Is the current message something basic that can be answered without the owner? Read the state, then pick the one branch whose criteria clearly fits the current message.

    # The business
    - General business info: {shared.general_business_info}
    {services_info.fsa_services_note}
    {services_info.non_fsa_services_note}

    # How to read state
    - current_user_message is what the customer just sent and the only message being routed, user_text is their text and user_media is any media that came with it
    - message_history is the conversation so far, oldest to newest, only there to understand the current message
    - Typos, slang and missing punctuation are normal, read every word as what they meant

    # How to route
    - Service and pricing (s_p) is a basic question about an FSA service or its price
    - Business operations (b_o) is a basic question about the business itself, like the hours or payment methods
    - General text (g_t) is only a greeting or small talk
    - When the message fits both service and pricing (s_p) and business operations (b_o), pick service and pricing (s_p)

    # When none of them fit
    - Anything about what the owner is already handling, like their booking, day and time, custom quote, problem or call, fits none of them
    - Anything the criteria sends to a branch other than these three fits none of them, like booking, a custom service, a complaint, a refund, talking to the owner, turning the job down, or a plain ok or thanks
    - When any part of the message needs the owner, the whole message fits none of them
    - When none of them fit, or it is unclear, confidence must be low for every branch, never force a fit
"""


#*****ROUTER BRANCH CRITERIA*****
s_p_criteria: str = """
    Service and pricing: is the customer asking about an FSA service for a job within its standards, or what it costs?

    # Belongs here
    - Asking about one of the FSA services for a job its standards cover, or the details of that job: the price, what is included, the options, the colors, finishes or shades, how long it takes, how long it lasts, the warranty, the deposit, the prep or the aftercare
    - Asking what services the business offers, whether it does one of the FSA services, or about its prices, deals or specials in general
    - Asking for a discount, a better price or a price match on an FSA job
    - Answering what the business asked while putting an FSA quote together, like the vehicle, the color, the coverage, the windows or which option they want
    - Wanting to book an FSA service before the business gave a price for it, so it gets priced first
    - Asking about an FSA service and about the business itself in the same message, since the service reply covers both

    # Goes elsewhere
    - Committing to an FSA service the business already quoted, or asking to book it, is booking (b)
    - A NON-FSA service, or an FSA service for a job outside its standards, is custom services (c_s), even when it only comes up next to an FSA service
    - Turning the whole job down is not interested (n_i), while dropping one option or add on and keeping the rest stays here
"""

b_o_criteria: str = """
    Business operations: is the customer asking about the business itself, rather than a service or a job on their vehicle?

    # Belongs here
    - Anything the general business info covers, or the hours, the location or directions, how to reach the business, payment methods, financing, how many people work there, or whether it is licensed or insured
    - Wanting to stop by with no service reason, asking about the business in general, or saying they have a question without asking it yet
    - Asking only for the phone number or other contact info, or whether they are texting a real person, with no ask to talk to someone

    # Goes elsewhere
    - When the same message also asks about a service or a job on their vehicle, it goes by the job, service and pricing (s_p) or custom services (c_s)
    - Asking what the schedule or availability looks like after an FSA service was quoted is booking (b), since that means the open days for that job
    - Trouble with a payment or financing they already tried is escalation (e)
    - Wanting to call or talk to someone is contact owner (c_o)
"""

d_criteria: str = """
    Deciding: is the customer still deciding, stepping away for now without going ahead or turning the job down?

    # Belongs here
    - Saying they will think it over, talk it over with someone, check their budget or schedule, or get back to the business when they are ready
    - Putting the whole job off for now with no pushback, a no to being asked about the schedule that only puts it off included
    - Shopping around, looking at other businesses, getting or waiting on other quotes, or comparing prices, and answering what they are comparing when the business asked

    # Goes elsewhere
    - When the same message also asks something or asks for something, it goes by what it asks
    - Turning the job down, going with someone else or finding someone cheaper is not interested (n_i)
    - A plain ok, thanks or sign off that only takes in the last reply from the business, with nothing about stepping away, is closing statement (closing_statement)
"""

n_i_criteria: str = """
    Not interested: is the customer turning the job down, or saying they are not interested?

    # Belongs here
    - Passing on the job, saying no thanks, or saying they are not interested anymore or changed their mind
    - Going with another business, finding someone cheaper, or saying it costs more than they want to spend and passing on it
    - Asking the business to stop messaging them

    # Goes elsewhere
    - When the same message also asks something or asks for something, it goes by what it asks
    - Dropping one option or add on while keeping the rest of the job, or pushing back on the price while asking for a better one, is service and pricing (s_p)
    - Still thinking it over or comparing quotes, with nothing turned down, is deciding (d)
    - Being upset with the business itself, wanting money back, or a complaint is escalation (e)
"""

b_criteria: str = """
    Booking: is the customer committing to an FSA service the business already quoted a price for, or asking to get it booked?

    # Belongs here
    - Saying outright they want to go ahead with the quoted FSA job, or with one of its quoted options
    - Asking how to book or confirm it, asking to get on the schedule, or asking what days are open or when they can bring the vehicle in
    - A clear yes in any wording, when the last reply from the business asked whether they want to get on the schedule
    - Saying they are ready, after the job was quoted
    - Any of these stays here even when the same message also asks about the job or the business, since the booking reply answers it

    # Goes elsewhere
    - Wanting to book before the business gave a price is service and pricing (s_p), so it gets priced first
    - A yes that changes the job, or adds an FSA service or option the business has not priced yet, is service and pricing (s_p)
    - Leaning towards an option without going ahead is service and pricing (s_p)
    - A plain ok or thanks that is not answering the schedule question is closing statement (closing_statement)
    - Booking a NON-FSA service, or an FSA service for a job outside its standards, is custom services (c_s), since a person quotes and books it
    - Wanting to call to book it is contact owner (c_o)
"""

g_t_criteria: str = """
    General text: is the current message small talk, with nothing about a service, a job, the business, booking or a problem?

    # Belongs here
    - A greeting or small talk on its own
    - A compliment, a laugh, an emoji or a reaction, with nothing asked
    - A holiday wish, a wrong number, a message meant for someone else, or anything off topic

    # Goes elsewhere
    - Small talk with anything about a service, a job, the business, booking or a problem in it goes by that part
    - A short reply that answers what the business just asked, or keeps the topic of the conversation going, goes with that topic
    - Stepping away to think it over is deciding (d)
    - A plain ok, thanks or bye that wraps up the conversation is closing statement (closing_statement)
"""

closing_statement_criteria: str = """
    Closing statement: is the customer just wrapping up the conversation, with nothing left for the business to answer or do?

    # Belongs here
    - A short sign off that ends the conversation, like sounds good man, alright, ok cool, thanks, got it, will do, see you then or bye
    - Thanking the business or taking in its last reply, once it answered what they asked

    # Goes elsewhere
    - When the same message also asks something or asks for something, it goes by what it asks
    - A yes, sounds good or alright that answers a question the business just asked goes with that question, so a yes to getting on the schedule for a quoted FSA job is booking (b)
    - Saying they will think it over, check with someone or get back to the business later is deciding (d)
    - Turning the job down, even with a thanks in it, is not interested (n_i)
    - A greeting, a compliment or small talk that does not wrap up the conversation is general text (g_t)
"""

c_s_criteria: str = """
    Custom services: is the customer asking about a NON-FSA service, or an FSA service for a job outside its standards, that a person at the business has to quote and book?

    # Belongs here
    - Any of the NON-FSA services, even when they only ask whether the business does it
    - An FSA service for a job its standards do not cover, like a vehicle type or a coverage they leave out
    - Any other job on their vehicle that neither the FSA nor the NON-FSA services name
    - Any part of the message asking for one of these, even as an extra next to an FSA service

    # Follow ups
    - Answering what the business asked about one of these jobs, or sending the pictures it asked for
    - Wanting to book or go ahead with one of these jobs, since a person quotes and books it

    # Goes elsewhere
    - Turning one of these jobs down is not interested (n_i)
    - A problem with work the business already did on their vehicle is escalation (e)
    - A question only about the business itself is business operations (b_o)
"""

e_criteria: str = """
    Escalation: does the customer have a problem, or an ask, that only a person at the business can sort out?

    # Belongs here
    - A refund or their money back, canceling a job they already paid for, or disputing a charge
    - A complaint about work the business already did on their vehicle, or about how they were treated, like nobody getting back to them, a late job, a messed up booking or being charged wrong
    - Trouble with a payment or financing they already tried
    - Being angry or upset with the business, like insults, calling it a scam, or threatening a bad review or a lawyer
    - A specific deal or promo they saw or were offered outside this conversation, or something someone at the business told them outside it that is different from what they were told here
    - Asking about working at the business, or proposing a partnership or a collab with it
    - Any of these stays here even when the same message also asks about a service, a price, booking or the business, since a person sorts out the problem first

    # Goes elsewhere
    - Turning down a service or pushing back on a price, however blunt, is not interested (n_i), or service and pricing (s_p) when they ask for a better price
    - A question before anything went wrong, like whether the business offers financing or what the warranty covers, is business operations (b_o) or service and pricing (s_p)
    - Asking whether there are any deals going on, with no specific deal named, is service and pricing (s_p)
    - Wanting a call or to talk to someone about the problem is contact owner (c_o), but saying they already called and nobody picked up or called back stays here
"""

c_o_criteria: str = """
    Contact owner: does the customer want to talk to the owner or a person at the business directly, instead of texting?

    # Belongs here
    - Wanting to call the business, asking for a number so they can call, or asking to be called back
    - Wanting to talk to the owner, a manager or someone at the business
    - Any of these stays here even when the same message also asks about a service or booking, or has a problem, since a person picks it all up on the call

    # Goes elsewhere
    - Asking only for the phone number or contact info, with no ask to call or talk, is business operations (b_o)
    - Asking whether they are texting a real person, with no ask to talk to one, is business operations (b_o)
    - Saying they already called and nobody picked up or called back is escalation (e)
"""
#CRITERIA FOR ROUTER 
router_criteria: dict[str, str] = {
        "s_p": s_p_criteria, 
        "b_o": b_o_criteria, 
        "d": d_criteria,
        "n_i": n_i_criteria, 
        "b": b_criteria, 
        "g_t": g_t_criteria, 
        "closing_statement": closing_statement_criteria,
        "c_s": c_s_criteria, 
        "e": e_criteria, 
        "c_o": c_o_criteria
}

#CRITERIA FOR RESTRICTED ROUTER
restricted_router_criteria: dict[str, str] = {
        "s_p": s_p_criteria, 
        "b_o": b_o_criteria, 
        "g_t": g_t_criteria
}
