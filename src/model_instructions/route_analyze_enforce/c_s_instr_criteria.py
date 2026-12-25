from src.model_instructions.all_examples.c_s_exs import c_s_analyze_exs as c_s_exs


c_s_instr_0: str = """
    Does the current users state pertain to the particular service of a commercial vehicle wrap?

    # Belongs here
    - Asking about putting the info of their company on a vehicle, like its logo, name, phone number or website, whether the business does it, or about its price, how much of the vehicle it covers, the warranty or how long it takes
    - Asking about wraps for a fleet, or for more than one work vehicle
    - Answering what the business asked while putting a commercial vehicle wrap quote together, like the vehicle, how many there are or what goes on it, since a short reply continues the topic of the last reply from the business
    - Asking about a commercial vehicle wrap next to another service, or comparing it with one, since every service asked about gets its own details
    - Asking about custom services in general without naming one, since then every custom service is on the table
"""
c_s_instr_1: str = """
    Does the current users state pertain to the particular service of vinyl wrap removal?

    # Belongs here
    - Asking about taking a vinyl wrap off a vehicle, whether the business does it, or about its price, the glue it leaves behind, the paint under it or how long it takes
    - Wanting an old wrap off before a new one goes on
    - Answering what the business asked while putting a vinyl wrap removal quote together, like the vehicle, how much of it is wrapped or how old the wrap is, since a short reply continues the topic of the last reply from the business
    - Asking about vinyl wrap removal next to another service, or comparing it with one, since every service asked about gets its own details
    - Asking about custom services in general without naming one, since then every custom service is on the table

    # Goes elsewhere
    - Taking off window tint or PPF, only a vinyl wrap coming off belongs here
"""
c_s_instr_2: str = """
    Does the current users state pertain to the particular service of a multi color vinyl wrap?

    # Belongs here
    - Asking about a vinyl wrap in more than one main color, like two tone, stripes, color blocks, camo or a printed design, whether the business does it, or about its price, its colors, its finishes, the warranty or how long it takes
    - A wrap with no material named counts as vinyl
    - Answering what the business asked while putting a multi color vinyl wrap quote together, like the vehicle, the colors or the design, since a short reply continues the topic of the last reply from the business
    - Asking about a multi color vinyl wrap next to another service, or comparing it with one, since every service asked about gets its own details
    - Asking about custom services in general without naming one, since then every custom service is on the table

    # Goes elsewhere
    - A wrap in one single color, no matter what vehicle it goes on
    - A wrap with company info on it or for a fleet, since that is a commercial vehicle wrap
    - Colored PPF in more than one color when vinyl never comes up, since that is multi color PPF
"""
c_s_instr_3: str = """
    Does the current users state pertain to the particular service of multi color colored paint protection film(Color PPF)?

    # Belongs here
    - Asking about colored PPF in more than one main color, like two tone or a different color on the hood and roof, whether the business does it, or about its price, its colors, its finishes, the warranty or how long it takes
    - Answering what the business asked while putting a multi color PPF quote together, like the vehicle, the colors or which panels get each one, since a short reply continues the topic of the last reply from the business
    - Asking about multi color PPF next to another service, or comparing it with one, like multi color PPF against a multi color wrap, since every service asked about gets its own details
    - Asking about custom services in general without naming one, since then every custom service is on the table

    # Goes elsewhere
    - Clear PPF, or colored PPF in one single color
    - A wrap in more than one color when PPF never comes up, since that is a multi color vinyl wrap
"""
c_s_analyzer_instructions: dict[str, str] = {
        "c_s_0": c_s_instr_0, 
        "c_s_1": c_s_instr_1,
        "c_s_2": c_s_instr_2,
        "c_s_3": c_s_instr_3
}


c_s_criteria_0: dict[str, str] = {"true": f"""
        The current message, read with the conversation, asks about putting company info on a vehicle or wrapping a fleet, answers what the business asked about a commercial vehicle wrap, or asks about custom services in general without naming one

        # Examples
        {c_s_exs.c_s_analyzer_examples(0)}
"""}

c_s_criteria_1: dict[str, str] = {"true": f"""
        The current message, read with the conversation, asks about taking a vinyl wrap off a vehicle, answers what the business asked about a vinyl wrap removal, or asks about custom services in general without naming one

        # Examples
        {c_s_exs.c_s_analyzer_examples(1)}
"""}

c_s_criteria_2: dict[str, str] = {"true": f"""
        The current message, read with the conversation, asks about a vinyl wrap in more than one main color, answers what the business asked about a multi color vinyl wrap, or asks about custom services in general without naming one

        # Examples
        {c_s_exs.c_s_analyzer_examples(2)}
"""}
c_s_criteria_3: dict[str, str] = {"true": f"""
        The current message, read with the conversation, asks about colored PPF in more than one main color, answers what the business asked about multi color PPF, or asks about custom services in general without naming one

        # Examples
        {c_s_exs.c_s_analyzer_examples(3)}
"""}

c_s_analyzer_criteria: dict[str, dict[str, str]] = {
        "c_s_0": c_s_criteria_0, 
        "c_s_1": c_s_criteria_1, 
        "c_s_2": c_s_criteria_2, 
        "c_s_3": c_s_criteria_3
}
