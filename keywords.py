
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

def event_status_colors():
    return {
        0: {"label": "Geplant", "color": "#235fbb"},
        1: {"label": "Veröffentlicht", "color": "#226338"},
        2: {"label": "Beendet", "color": "#666d78"},
        3: {"label": "Abgesagt", "color": "#ad2424"}
    }
