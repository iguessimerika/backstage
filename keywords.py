
def event_status():
    return {
        0: "Geplant",
        1: "Veröffentlicht",
        2: "Beendet",
        3: "Abgesagt"
    }
    
def event_status_reverse():
    return {
        "planned": 0,
        "published": 1,
        "completed": 2,
        "cancelled": 3
    }