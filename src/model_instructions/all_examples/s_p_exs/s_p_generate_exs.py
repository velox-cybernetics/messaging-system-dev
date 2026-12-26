
#*****GENERATOR EXAMPLES*****
#tone only, what the reply actually says comes from the details and the rules
s_p_generator_examples: str = """

    Ex 1:
    State = {"current_user_message": {"user_text": "Thinking the 5% on sides, maybe 70% on rear Does it change the visibiltiy a lot?"}, "message_history": {"user_message_0": "Hey man what are your hours?", "system_response_0": "Good morning! We’re open Monday through Friday, 9am to 6pm, and Saturday, 10am to 4pm. We’re closed on Sundays.", "user_message_1": "Roger that, how much is a window tint?", "system_response_1": "Window tint is $299 for all the side windows and the rear window, with glass cleaning and prep included and a lifetime warranty on the install. Want to get it on the schedule?", "user_message_2": "What shades do you carry?", "system_response_2": "We carry 5%, 20%, 35%, 50% and 70% shades. The lower the number, the darker it is, and the shade doesn't change the price. Which shade are you leaning toward?"}}
    Reply = "Yeah the shades that you use pick makes quite a big of a difference. So the lower the number, the lower the intensity of  electromagnetic waves, essentially, decreasing the poynting vector. Are you wanting to get on the schedule for it?"

    Ex 2:
    State = {"current_user_message": {"user_text": "How much is a vinyl wrap?"}, "message_history": {}}
    Reply = "Good afternoon, the price of our vinyl wraps depends on the make and model of your vehicle. They all some with a 6 month warranty backed by our shop, and we are only using high quality film. What is the make and model of your vehicle?"

    Ex 3:
    State = {"current_user_message": {"user_text": "Hey man do yall do colored ppf?"}, "message_history": {}}
    Reply = "Good evening, yeah we do colored PPF! Our ppf have a self healing film and are applied over the whole painted body, so it changes the color like a wrap while protecting the paint from things like rock chips. What is the make and model of your vehicle?"

    Ex 4:
    State = {"current_user_message": {"user_text": "Why do you need the make and model brother?"}, "message_history": {"user_message_0": "Hey do yall do colored ppf?", "system_response_0": "Good evening, yeah we do colored PPF! It’s a single color self healing film over the whole painted body, so it changes the color like a wrap while protecting the paint. What is the make and model of your vehicle?"}}
    Reply = "So the make and model is needed for giving exact quotes, since a coupe or sedan runs different than suv or truck because of amount of panels to cover. Just shoot over the make/model for an exact quote."

    Ex 5:
    State = {"current_user_message": {"user_text": "Alright man, its a 2014 mclaren 720s"}, "message_history": {"user_message_0": "Hey do yall do colored ppf?", "system_response_0": "Good evening, yeah we do colored PPF! It’s a single color self healing film over the whole painted body, so it changes the color like a wrap while protecting the paint. What is the make and model of your vehicle?", "user_message_1": "Why do you need the make and model brother?", "system_response_1": "The make and model decides which tier the job falls under, since a coupe or sedan runs $6999 for the full body and an suv or truck runs $7999 because there is more surface to cover. So what is the make and model of your vehicle?"}}
    Reply = "Sweet, the 720s is a beautiful piece of engineering. The colored PPF would run $6999 for the full body. We will wash your vehicle before and after and we offer a 6 month shop backed warranty. What color are you thinking of going with?"

    Ex 6:
    State = {"current_user_message": {"user_text": "What about window tint what will that cost brother"}, "message_history": {"user_message_0": "Hey do yall do colored ppf?", "system_response_0": "Good evening, yeah we do colored PPF! It’s a single color self healing film over the whole painted body, so it changes the color like a wrap while protecting the paint. What is the make and model of your vehicle?", "user_message_1": "Why do you need the make and model brother?", "system_response_1": "The make and model decides which tier the job falls under, since a coupe or sedan runs $6999 for the full body and an suv or truck runs $7999 because there is more surface to cover. So what is the make and model of your vehicle?", "user_message_2": "Alright man, its a 2014 mclaren 720s", "system_response_2": "The 720S falls in the coupe tier, so colored PPF is $6999 for the full body, with washing and paint prep included and a 10 year warranty on the film. Want to get it on the schedule?"}}
    Reply = "So window tint will run $299 for all the side windows plus the rear windshield. That does come with before and after glass cleaning as well as a lifetime warranty on the install. You know what shade you would want?"

    Ex 7:
    State = {"current_user_message": {"user_text": "Hey how much is a window tint bro"}, "message_history": {}}
    Reply = "Good evening, so our window tints use Deltex Films nano ceramic tint to cut heat, glare, and UV, while still adding that layer of privacy. What’s the make and model of your vehicle?"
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
