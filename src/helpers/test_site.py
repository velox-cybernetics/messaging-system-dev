#*****IMPORTS*****
import os

import requests


#*****INFO*****
#sends what happened behind a reply to the testing site, call it right after send_reply so the site puts it under that reply
def send_info(id: str, channel: str, branch: str, analyzer_codes: list[str], first_reply: str, regen_reply: str, enforcer_result: tuple[bool, str]) -> None:
    #real customers never see any of this
    if(channel != "test_site"):
        return None

    enforcer_flagged, enforcer_reason = enforcer_result

    #flagged means the regen one went out
    reply_sent: str = first_reply

    if(enforcer_flagged):
        reply_sent = regen_reply

    #*****SEND*****
    info: dict = {"branch": branch, "analyzer_codes": analyzer_codes, "regen_reply": enforcer_flagged, "enforcer_flagged": enforcer_flagged, "enforcer_reason": enforcer_reason, "first_reply": first_reply, "reply_sent": reply_sent}

    site_send_url: str = f"{os.getenv('SITE_BASE_URL')}/chats/messages"

    headers: dict[str, str] = {"Authorization": f"Bearer {os.getenv('SITE_SEND_KEY')}", "Content-Type": "application/json"}

    payload: dict = {"recipient": id, "text": "", "info": info}

    #the reply is already out, so lost info is only worth a print
    try:
        response = requests.post(site_send_url, headers=headers, json=payload, timeout=15)

        response.raise_for_status()

    except requests.exceptions.RequestException as error:
        print(f"TEST SITE INFO SEND ERROR: {error}")
