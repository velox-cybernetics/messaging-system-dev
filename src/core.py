import messaging_system as ms

SHOP_TZ: str = "America/Chicago"

def run_system(messaging_batch: list, channel: str, id: str) -> None:
    state: dict = ms.state_create(messaging_batch, channel, id, SHOP_TZ)
    
    print(state)

    



