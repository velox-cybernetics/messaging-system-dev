from src.model_instructions.all_examples.s_p_exs import s_p_analyze_enforce_exs as s_p_exs

s_p_0_instr: str = """
    Does the current users state, pertain to the particular service of window tint?

    # Belongs here
    - Asking about window tint, whether the business does it, or about its price, its shades, the windows it covers, taking old tint off, the warranty or how long it takes
    - Answering what the business asked while putting a window tint quote together, like the vehicle, which windows or how dark, since a short reply continues the topic of the last reply from the business
    - Asking about window tint next to another service, or comparing it with one, since every service asked about gets its own details
    - Asking about the services or the prices in general without naming one, since then every service is on the table

    # Goes elsewhere
    - Ceramic coating, since that goes on the paint and not on the windows
"""
s_p_1_instr: str = """
    Does the current users state pertain to the particular service of vinyl wrap?

    # Belongs here
    - Asking about a vinyl wrap or a color change with vinyl, whether the business does it, or about its price, its colors, its finishes, the warranty or how long it takes
    - Answering what the business asked while putting a vinyl wrap quote together, like the vehicle, the color it is now or the color they want, since a short reply continues the topic of the last reply from the business
    - Asking about a vinyl wrap next to another service, or comparing it with one, like a wrap against colored PPF, since every service asked about gets its own details
    - Asking about the services or the prices in general without naming one, since then every service is on the table
"""
s_p_2_instr: str = """
    Does the current users state pertain to the particular service of clear paint protection film(PPF)?

    # Belongs here
    - Asking about clear PPF or clear bra, whether the business does it, or about its price, the coverage, the finish, the warranty or how long it takes
    - PPF or clear bra with no color named counts as clear PPF
    - Answering what the business asked while putting a clear PPF quote together, like the vehicle, the coverage or the finish, since a short reply continues the topic of the last reply from the business
    - Asking about clear PPF next to another service, or comparing it with one, since every service asked about gets its own details
    - Asking about the services or the prices in general without naming one, since then every service is on the table
"""
s_p_3_instr: str = """
    Does the current users state pertain to the particular service of colored paint protection film(Color PPF)?

    # Belongs here
    - Asking about colored PPF, or a color change with paint protection film, whether the business does it, or about its price, its colors, its finishes, the warranty or how long it takes
    - Answering what the business asked while putting a colored PPF quote together, like the vehicle, the color it is now or the color they want, since a short reply continues the topic of the last reply from the business
    - Asking about colored PPF next to another service, or comparing it with one, like colored PPF against a vinyl wrap, since every service asked about gets its own details
    - Asking about the services or the prices in general without naming one, since then every service is on the table
"""
s_p_4_instr: str = """
    Does the current users state pertain to the particular service of ceramic coating?

    # Belongs here
    - Asking about ceramic coating, whether the business does it, or about its price, its protection benefits, its finishes, the warranty or how long it takes
    - Answering what the business asked while putting a ceramic coating quote together, like the vehicle or whether they know the protection benefits, since a short reply continues the topic of the last reply from the business
    - Asking about ceramic coating next to another service, or comparing it with one, like ceramic coating against clear PPF, since every service asked about gets its own details
    - Asking about the services or the prices in general without naming one, since then every service is on the table
"""

s_p_analyzer_instructions: dict[str, str] = {
        "s_p_0": s_p_0_instr, 
        "s_p_1": s_p_1_instr, 
        "s_p_2": s_p_2_instr, 
        "s_p_3": s_p_3_instr,
        "s_p_4": s_p_4_instr
}


#*****ANALYZER CRITERIA*****
s_p_0_criteria: dict[str, str] = {
        "true": f"""

        The current message, read with the conversation, asks about window tint, answers what the business asked about window tint, or asks about the services in general without naming one

        # Examples
        {s_p_exs.s_p_analyzer_criteria_examples(0)}
        """
}
s_p_1_criteria: dict[str, str] = {
        "true": f"""

        The current message, read with the conversation, asks about a vinyl wrap, answers what the business asked about a vinyl wrap, or asks about the services in general without naming one

        # Examples
        {s_p_exs.s_p_analyzer_criteria_examples(1)}
        """
}
s_p_2_criteria: dict[str, str] = {
        "true": f"""

        The current message, read with the conversation, asks about clear PPF, answers what the business asked about clear PPF, or asks about the services in general without naming one

        # Examples
        {s_p_exs.s_p_analyzer_criteria_examples(2)}
        """
}
s_p_3_criteria: dict[str, str] = {
        "true": f"""

        The current message, read with the conversation, asks about colored PPF, answers what the business asked about colored PPF, or asks about the services in general without naming one

        # Examples
        {s_p_exs.s_p_analyzer_criteria_examples(3)}
        """
}
s_p_4_criteria: dict[str, str] = {
        "true": f"""

        The current message, read with the conversation, asks about ceramic coating, answers what the business asked about ceramic coating, or asks about the services in general without naming one

        # Examples
        {s_p_exs.s_p_analyzer_criteria_examples(4)}
        """
}

#critiera dict
s_p_analyzer_criteria: dict[str, dict[str, str]] = {
        "s_p_0": s_p_0_criteria, 
        "s_p_1": s_p_1_criteria, 
        "s_p_2": s_p_2_criteria, 
        "s_p_3": s_p_3_criteria,
        "s_p_4": s_p_4_criteria
}


#*****ENFORCER INSTRUCTIONS*****
#the reply asking a question the business already asked
s_p_enforcer_instr_0: str = f"""
    Is the current reply REPEATING a question exactly?

    # Examples
    {s_p_exs.s_p_enforcer_examples(0)}
"""

#every rule the reply gets checked against before it goes out
s_p_enforcer_instructions: list[str] = [s_p_enforcer_instr_0]
