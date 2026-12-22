#General info 
general_business_info: dict[str, str] = { 
        "field_of_work" : "the business is a car customaztion shop", 
        "waiting_area" : "there is a waiting area, with cushioned seats and coffee makers", 
        "years_in_business" : "the business has been doing business since 2012", 
        "payment_methods" : "accept all, and do finacing through affirm" 
}


#FSA Services
fsa_services_list: list[str] = ["window tint", "vinyl wrap", "clear paint protection film(PPF)", "colored paint protection film(Color PPF)"]
fsa_services_standards: dict[str, str] = {
        "window_tint" : "any vehicle wanting to get there windows tinted\nAny vehicle wanting to get removal of window tint\nAny person asking questions or quotes about window tint",
        "vinly_wrap" : "any coupe, sedans, trucks, or suvs wanting to get a single color vinyl wrap on there road_legal vehicle", 
        "clear_PPF" : "any coupes, sedans, trucks, or suvs wanting to get a clear paint protection film applied on their full vehicle, full frontal vehicle, windshield, or impact protection specfifc spots",
        "color_PPF" : "any coupes, sedans, trucks, or suvs wanting to get a single color paint protection film applied to their full vehicle, not parts"
}
fsa_services_note: str = f"""
    # FSA Services Defined:

    - Full System Autonomy services(FSA services) are those services that the messaging_system can fully handle without human intervention. 
    - That is customers asking for quotes on these services, can be quoted and booked fully by the messaging_system system, without ever needing a human.

    # FSA Services Criteria Defined:

    - FSA services are the following services:\n{fsa_services_list}
    - For each FSA service, the standards for which the service falls within being an fsa services is defined as such:\n{fsa_services_standards}
"""


#NON-FSA Services 
non_fsa_services_list: list = ["commerical vehicle wraps", "vinyl wrap removal", "multi color film vinyl wrap", "multi color colored ppf"]
non_fsa_services_standards: dict[str, str] = {
        "commerical_vehicle_wrap" : "Any vehicle or fleet of vehicles wanting to put their business information on their vehicle or fleet of vehicles",
        "vinyl_wrap_removal " : "any vehicle wanting to remove current vinyl wrap from their vehicle",
        "multi_color_vinly_wrap" : "any vehicle wanting to apply a vinyl wrap that is not mainly one consistent color and not a fleet of vehicles, or vehicle wanting their business information wrapped on it",
        "multi_color_colored_PPF" : "any vehicle wanting to apply colored ppf to their vehicle that is not mainly one consistent color,"
}
non_fsa_services_note: str = f"""
    # NON-FSA Services Defined: 

    - Non Full System Autonomy services(NON-FSA services) are those services that the messaging_system can NOT fully handle without eventual human intervention
    - That is customers asking for quotes on these services, that will end in definte human intervention so a human can give them a quote and book them after the system collected the needed information
    
    # NON-FSA Services Criteria Defined:

    - NON-FSA Services are defintely the following services:\n{non_fsa_services_list}
    - that are defined within the standards as such:\n{non_fsa_services_standards}
    - NON-FSA Services are also any service that is a FSA_Service, NOT DEFINED WITHIN ITS STANDARDS
"""


