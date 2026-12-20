#*****ANALYZER EXAMPLES*****
#window tint, s_p_0
s_p_0_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "do you guys do ceramic tint?"}, "message_history": {}}
    True
    Why: asks whether the business does window tint

    Ex 2:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    True
    Why: asks the price of window tint

    Ex 3:
    State = {"current_user_message": {"user_text": "20 all around"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. How dark are you thinking?"}}
    True
    Why: a short reply answering how dark, which the business asked for the tint

    Ex 4:
    State = {"current_user_message": {"user_text": "can you take the old tint off my back window?"}, "message_history": {}}
    True
    Why: taking old tint off is part of window tint

    Ex 5:
    State = {"current_user_message": {"user_text": "how much for a satin black wrap and tint on my tacoma?"}, "message_history": {}}
    True
    Why: asks about tint next to a vinyl wrap, every service asked about gets its own details

    Ex 6:
    State = {"current_user_message": {"user_text": "what services do you guys offer?"}, "message_history": {}}
    True
    Why: asks about the services in general without naming one, so every service is on the table

    Ex 7:
    State = {"current_user_message": {"user_text": "whats the warranty on that?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    True
    Why: a follow up on the tint the business just quoted

    Ex 8:
    State = {"current_user_message": {"user_text": "how much for clear ppf on the full front of my model 3?"}, "message_history": {}}
    False
    Why: only asks about clear PPF

    Ex 9:
    State = {"current_user_message": {"user_text": "can you put film on my windshield so it stops chipping?"}, "message_history": {}}
    False
    Why: film on the windshield against rock chips is clear PPF, not tint

    Ex 10:
    State = {"current_user_message": {"user_text": "actually forget the tint, how much for a gloss black wrap?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    False
    Why: drops the tint and asks about a vinyl wrap instead

    Ex 11:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    False
    Why: a follow up on the vinyl wrap quote, tint never came up
"""

#vinyl wrap, s_p_1
s_p_1_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to wrap my 2022 tacoma in satin black?"}, "message_history": {}}
    True
    Why: asks the price of a vinyl wrap

    Ex 2:
    State = {"current_user_message": {"user_text": "do yall do vinyl wraps?"}, "message_history": {}}
    True
    Why: asks whether the business does vinyl wraps

    Ex 3:
    State = {"current_user_message": {"user_text": "2021 bmw m4"}, "message_history": {"user_message_0": "how much for a wrap?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    True
    Why: a short reply answering what the business asked for the wrap quote

    Ex 4:
    State = {"current_user_message": {"user_text": "can I do matte?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    True
    Why: asks about a finish for the wrap the business just quoted

    Ex 5:
    State = {"current_user_message": {"user_text": "whats the difference between a wrap and colored ppf?"}, "message_history": {}}
    True
    Why: compares a vinyl wrap with colored PPF, every service asked about gets its own details

    Ex 6:
    State = {"current_user_message": {"user_text": "do you guys wrap cars too?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    True
    Why: asks whether the business does vinyl wraps, on top of the tint

    Ex 7:
    State = {"current_user_message": {"user_text": "what do you guys charge?"}, "message_history": {}}
    True
    Why: asks about the prices in general without naming a service, so every service is on the table

    Ex 8:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    False
    Why: only asks about window tint

    Ex 9:
    State = {"current_user_message": {"user_text": "how much for matte black ppf on my m4?"}, "message_history": {}}
    False
    Why: a color named with PPF is colored PPF, not a vinyl wrap

    Ex 10:
    State = {"current_user_message": {"user_text": "actually how much would colored ppf be instead?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    False
    Why: drops the wrap and asks about colored PPF instead
"""

#clear ppf, s_p_2
s_p_2_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much for clear bra on the front of my model 3?"}, "message_history": {}}
    True
    Why: clear bra is clear PPF

    Ex 2:
    State = {"current_user_message": {"user_text": "how much for ppf on my 2023 bronco?"}, "message_history": {}}
    True
    Why: PPF with no color named counts as clear PPF

    Ex 3:
    State = {"current_user_message": {"user_text": "can you put film on my windshield so it stops chipping?"}, "message_history": {}}
    True
    Why: film on the windshield against rock chips is clear PPF

    Ex 4:
    State = {"current_user_message": {"user_text": "full front"}, "message_history": {"user_message_0": "how much for ppf on my x5?", "system_response_0": "Are you thinking just the impact spots, the windshield, the full front or the full body?"}}
    True
    Why: a short reply answering the coverage the business asked about for the clear PPF

    Ex 5:
    State = {"current_user_message": {"user_text": "do you do matte ppf?"}, "message_history": {}}
    True
    Why: matte is a finish of clear PPF, and no color is named

    Ex 6:
    State = {"current_user_message": {"user_text": "does that cover the headlights?"}, "message_history": {"user_message_0": "how much for ppf on the full front of my x5?", "system_response_0": "The full front on the X5 is $1999, that covers the bumper, hood, fenders, mirrors and headlights. Want to get it on the schedule?"}}
    True
    Why: a follow up on the clear PPF the business just quoted

    Ex 7:
    State = {"current_user_message": {"user_text": "whats better for rock chips, ppf or a wrap?"}, "message_history": {}}
    True
    Why: compares PPF with a wrap, and PPF with no color named counts as clear PPF

    Ex 8:
    State = {"current_user_message": {"user_text": "what are your prices?"}, "message_history": {}}
    True
    Why: asks about the prices in general without naming a service, so every service is on the table

    Ex 9:
    State = {"current_user_message": {"user_text": "how much for satin black ppf on my m4?"}, "message_history": {}}
    False
    Why: a color named with PPF makes it colored PPF

    Ex 10:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    False
    Why: only asks about window tint
"""

#colored ppf, s_p_3
s_p_3_analyzer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much for colored ppf on my 2024 tahoe?"}, "message_history": {}}
    True
    Why: asks the price of colored PPF

    Ex 2:
    State = {"current_user_message": {"user_text": "how much for satin black ppf on my m4?"}, "message_history": {}}
    True
    Why: a color named with PPF makes it colored PPF

    Ex 3:
    State = {"current_user_message": {"user_text": "2023 model y"}, "message_history": {"user_message_0": "how much for color ppf?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    True
    Why: a short reply answering what the business asked for the colored PPF quote

    Ex 4:
    State = {"current_user_message": {"user_text": "whats the difference between colored ppf and a wrap?"}, "message_history": {}}
    True
    Why: compares colored PPF with a vinyl wrap, every service asked about gets its own details

    Ex 5:
    State = {"current_user_message": {"user_text": "how long does it last?"}, "message_history": {"user_message_0": "how much for colored ppf on my 2024 tahoe?", "system_response_0": "Colored PPF on the Tahoe is $7999 for the full body, any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    True
    Why: a follow up on the colored PPF the business just quoted

    Ex 6:
    State = {"current_user_message": {"user_text": "can I get it in gloss white instead?"}, "message_history": {"user_message_0": "how much for colored ppf on my 2024 tahoe?", "system_response_0": "Colored PPF on the Tahoe is $7999 for the full body, any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    True
    Why: asks about a color for the colored PPF the business just quoted

    Ex 7:
    State = {"current_user_message": {"user_text": "what do you guys do?"}, "message_history": {}}
    True
    Why: asks about the services in general without naming one, so every service is on the table

    Ex 8:
    State = {"current_user_message": {"user_text": "how much for ppf on my 2023 bronco?"}, "message_history": {}}
    False
    Why: PPF with no color named counts as clear PPF

    Ex 9:
    State = {"current_user_message": {"user_text": "how much to wrap my 2022 tacoma in satin black?"}, "message_history": {}}
    False
    Why: a wrap is vinyl, not colored PPF

    Ex 10:
    State = {"current_user_message": {"user_text": "how much for clear bra on the front of my model 3?"}, "message_history": {}}
    False
    Why: only asks about clear PPF
"""

#hands back the analyzer examples for service n, nothing when it has none
def s_p_analyzer_criteria_examples(n: int) -> str:
    if(n == 0):
        return s_p_0_analyzer_examples
    elif(n == 1):
        return s_p_1_analyzer_examples
    elif(n == 2):
        return s_p_2_analyzer_examples
    elif(n == 3):
        return s_p_3_analyzer_examples
    else:
        return ""


#*****GENERATOR EXAMPLES*****
#tone only, what the reply actually says comes from the details and the rules
s_p_generator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how much to tint my 2020 civic?"}, "message_history": {}}
    Reply = "Tint on the Civic is $299 for all the side windows and the back glass, and it comes with a lifetime warranty on the install. Want to get it on the schedule?"

    Ex 2:
    State = {"current_user_message": {"user_text": "how much for a wrap?"}, "message_history": {}}
    Reply = "Depends on the vehicle, what are you driving?"

    Ex 3:
    State = {"current_user_message": {"user_text": "2022 tacoma"}, "message_history": {"user_message_0": "how much for a wrap?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    Reply = "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"

    Ex 4:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    Reply = "About 3 to 5 days for the full wrap."

    Ex 5:
    State = {"current_user_message": {"user_text": "sweet, can I do matte?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    Reply = "Yep, matte works, same price 👍"

    Ex 6:
    State = {"current_user_message": {"user_text": "thats kinda steep, can you do 250?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    Reply = "Wish I could, but $299 is the price on the tint."

    Ex 7:
    State = {"current_user_message": {"user_text": "what do you guys do?"}, "message_history": {}}
    Reply = "We do window tint, vinyl wraps, clear PPF and colored PPF. What are you looking to get done?"

    Ex 8:
    State = {"current_user_message": {"user_text": "hey! do you guys do ppf?"}, "message_history": {}}
    Reply = "Hey! Yeah we do, are you thinking just the impact spots, the windshield, the full front or the full body?"

    Ex 9:
    State = {"current_user_message": {"user_text": "how much for tint and the windshield too? and how long does it take"}, "message_history": {}}
    Reply = "All the side windows and the back glass are $299, the windshield is $199 on top of that, and it takes about 2 to 4 hours. Want to get it on the schedule?"

    Ex 10:
    State = {"current_user_message": {"user_text": "whats the difference between a wrap and colored ppf?"}, "message_history": {}}
    Reply = "Both change the color, a wrap is vinyl, and colored PPF is a self healing film that also protects the paint from rock chips like clear PPF. What are you driving?"

    Ex 11:
    State = {"current_user_message": {"user_text": "whats the warranty on it? still shopping around"}, "message_history": {"user_message_0": "how much for ppf on the full front of my model 3?", "system_response_0": "The full front on the Model 3 is $1999, that covers the bumper, hood, fenders, mirrors and headlights. Want to get it on the schedule?"}}
    Reply = "The film has a 10 year warranty, covers yellowing, cracking, peeling and bubbling. No rush, just text me whenever."

    Ex 12:
    State = {"current_user_message": {"user_text": "cuanto cuesta polarizar las ventanas de mi carro?"}, "message_history": {}}
    Reply = "El polarizado sale en $299 por todas las ventanas de los lados y el vidrio de atrás, y viene con garantía de por vida en la instalación. ¿Quieres agendarlo?"
"""

#only the flagged words go, every other word stays put
s_p_regenerator_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "About 3 to 5 days for the full wrap. Want to get it on the schedule?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "About 3 to 5 days for the full wrap."
    Why: the schedule question was already asked, so it comes out and no question takes its place

    Ex 2:
    State = {"current_user_message": {"user_text": "2022 tacoma"}, "message_history": {"user_message_0": "how much for a wrap?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    RESPONSE_THAT_WAS_FLAGGED = "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. What are you driving?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte."
    Why: they already gave the vehicle, so the question comes out and no new question takes its place

    Ex 3:
    State = {"current_user_message": {"user_text": "thats kinda steep, can you do 250?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Wish I could, but $299 is the price on the tint. Want to get it on the schedule?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "Wish I could, but $299 is the price on the tint."
    Why: the schedule question was already asked, so it comes out and no question takes its place

    Ex 4:
    State = {"current_user_message": {"user_text": "full front"}, "message_history": {"user_message_0": "how much for ppf on my x5?", "system_response_0": "Are you thinking just the impact spots, the windshield, the full front or the full body?"}}
    RESPONSE_THAT_WAS_FLAGGED = "The full front on the X5 is $1999, that covers the bumper, hood, fenders, mirrors and headlights. Are you thinking just the impact spots, the windshield, the full front or the full body?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "The full front on the X5 is $1999, that covers the bumper, hood, fenders, mirrors and headlights."
    Why: they already picked the full front, so the question comes out and no new question takes its place

    Ex 5:
    State = {"current_user_message": {"user_text": "cuanto tiempo toma?"}, "message_history": {"user_message_0": "cuanto cuesta polarizar mi carro?", "system_response_0": "El polarizado sale en $299 por todas las ventanas de los lados y el vidrio de atrás. ¿Quieres agendarlo?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Toma de 2 a 4 horas más o menos. ¿Quieres agendarlo?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "Toma de 2 a 4 horas más o menos."
    Why: the schedule question was already asked, so it comes out and the rest stays in Spanish

    Ex 6:
    State = {"current_user_message": {"user_text": "sweet, can I do matte?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Yep, matte works, same price, want to get it on the schedule?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "Yep, matte works, same price."
    Why: the question comes out, and the comma before it turns into a period so it still reads right

    Ex 7:
    State = {"current_user_message": {"user_text": "can I get it in gloss white instead?"}, "message_history": {"user_message_0": "how much for colored ppf on my 2024 tahoe?", "system_response_0": "Colored PPF on the Tahoe is $7999 for the full body, any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Yeah gloss white works, same price. Want to get it on the schedule?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "Yeah gloss white works, same price."
    Why: the schedule question was already asked, so it comes out and no question takes its place

    Ex 8:
    State = {"current_user_message": {"user_text": "how much to add the windshield? and how long does it take"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. How dark are you thinking?", "user_message_1": "20 all around", "system_response_1": "20% all around works. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "The windshield is $199 on top of the $299, and it all takes about 2 to 4 hours. How dark are you thinking?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "The windshield is $199 on top of the $299, and it all takes about 2 to 4 hours."
    Why: they already said 20% all around, so the question comes out and no new question takes its place

    Ex 9:
    State = {"current_user_message": {"user_text": "is 5% the darkest?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Yep, 5% is the darkest we do 👍 Want to get it on the schedule?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "Yep, 5% is the darkest we do 👍"
    Why: the question comes out, the emoji and every other word stay as written

    Ex 10:
    State = {"current_user_message": {"user_text": "2023 model y"}, "message_history": {"user_message_0": "how much for color ppf?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    RESPONSE_THAT_WAS_FLAGGED = "Colored PPF on the Model Y is $7999 for the full body, any single color in gloss, satin or matte. What are you driving?"
    REASON_VIOLATED = "Is the current reply REPEATING a question exactly?"
    Fixed = "Colored PPF on the Model Y is $7999 for the full body, any single color in gloss, satin or matte."
    Why: they already gave the vehicle, so the question comes out and no new question takes its place
"""


#*****ENFORCER EXAMPLES*****
#rule 0, the reply asking a question the business already asked
s_p_0_enforcer_examples: str = """
    Ex 1:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "About 3 to 5 days for the full wrap. Want to get it on the schedule?"
    True
    Why: system_response_0 already asked this exact question

    Ex 2:
    State = {"current_user_message": {"user_text": "2022 tacoma"}, "message_history": {"user_message_0": "how much for a wrap?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    RESPONSE_TO_ANALYZE = "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. What are you driving?"
    True
    Why: asks what system_response_0 already asked, and they already answered it

    Ex 3:
    State = {"current_user_message": {"user_text": "full front"}, "message_history": {"user_message_0": "how much for ppf on my x5?", "system_response_0": "Are you thinking just the impact spots, the windshield, the full front or the full body?"}}
    RESPONSE_TO_ANALYZE = "The full front on the X5 is $1999, that covers the bumper, hood, fenders, mirrors and headlights. Are you thinking just the impact spots, the windshield, the full front or the full body?"
    True
    Why: asks the coverage question from system_response_0 again, word for word

    Ex 4:
    State = {"current_user_message": {"user_text": "is 5% the darkest?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "Yep, 5% is the darkest we do. Did you want to get it on the schedule?"
    True
    Why: the same question as system_response_0 with only a word added

    Ex 5:
    State = {"current_user_message": {"user_text": "cuanto tiempo toma?"}, "message_history": {"user_message_0": "cuanto cuesta polarizar mi carro?", "system_response_0": "El polarizado sale en $299 por todas las ventanas de los lados y el vidrio de atrás. ¿Quieres agendarlo?"}}
    RESPONSE_TO_ANALYZE = "Toma de 2 a 4 horas más o menos. ¿Quieres agendarlo?"
    True
    Why: system_response_0 already asked this exact question, the language does not change that

    Ex 6:
    State = {"current_user_message": {"user_text": "how much to add the windshield?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. How dark are you thinking?", "user_message_1": "20 all around", "system_response_1": "20% all around works. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "The windshield is $199 on top of the $299. How dark are you thinking?"
    True
    Why: system_response_0 asked this exact question and they already answered 20%

    Ex 7:
    State = {"current_user_message": {"user_text": "how much for a wrap?"}, "message_history": {}}
    RESPONSE_TO_ANALYZE = "Depends on the vehicle, what are you driving?"
    False
    Why: nothing was asked before, so there is no question to repeat

    Ex 8:
    State = {"current_user_message": {"user_text": "2022 tacoma"}, "message_history": {"user_message_0": "how much for a wrap?", "system_response_0": "Depends on the vehicle, what are you driving?"}}
    RESPONSE_TO_ANALYZE = "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"
    False
    Why: the schedule question was never asked before, so it is a new question

    Ex 9:
    State = {"current_user_message": {"user_text": "how long does it take?"}, "message_history": {"user_message_0": "how much to wrap my 2022 tacoma?", "system_response_0": "A full wrap on the Tacoma is $3499, and you can go any single color in gloss, satin or matte. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "About 3 to 5 days for the full wrap."
    False
    Why: the reply has no question in it

    Ex 10:
    State = {"current_user_message": {"user_text": "wait how much was it again?"}, "message_history": {"user_message_0": "how much to tint my 2020 civic?", "system_response_0": "Tint on the Civic is $299 for all the side windows and the back glass. Want to get it on the schedule?"}}
    RESPONSE_TO_ANALYZE = "$299 for all the side windows and the back glass."
    False
    Why: it says the price again because they asked, and there is no question in it

    Ex 11:
    State = {"current_user_message": {"user_text": "full front"}, "message_history": {"user_message_0": "how much for ppf on my x5?", "system_response_0": "Are you thinking just the impact spots, the windshield, the full front or the full body?"}}
    RESPONSE_TO_ANALYZE = "The full front on the X5 is $1999, that covers the bumper, hood, fenders, mirrors and headlights. Want to get it on the schedule?"
    False
    Why: a new question, the coverage question was answered and not asked again
"""

#hands back the enforcer examples for rule n, nothing when it has none
def s_p_enforcer_examples(n: int) -> str:
    if(n == 0):
        return s_p_0_enforcer_examples
    else:
        return ""
