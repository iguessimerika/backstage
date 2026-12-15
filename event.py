from database.event_genre import dbdata_eventgenre, dbstruct_eventgenre
from database.event import dbdata_event, dbstruct_event
from database.address import dbdata_address, dbstruct_address
from flask import request


def init_event_dbs():
    dbstruct_event.create_event_table()
    dbstruct_eventgenre.create_eventgenre_table()
    dbstruct_address.create_address_table()
    
def save_event(form_data, organizer_id):
    address_data = {
        "street": form_data.get("address-street"),
        "building_no": form_data.get("address-building-no"),
        "zip": form_data.get("address-zip"),
        "city": form_data.get("address-city"),
        "country": form_data.get("address-country")
    }
    address_id = dbdata_address.create_address(address_data)
    
    # put together begin and end date
    event_start = form_data.get("event-start")
    event_end = form_data.get("event-end")
    
    event_date = form_data.get("event-date")
    multi_day = bool(int(form_data.get("event-multi-day") or "0"))
    event_end_date = form_data.get("event-end-date")
    
    begin_date = f"{event_date} {event_start}"
    end_date = f"{event_end_date} {event_end}" if multi_day else f"{event_date} {event_end}"
    
    event_data = {
        "name": form_data.get("event-name", "").strip(),
        "organizer_id": organizer_id,
        "begin_date": begin_date,
        "end_date": end_date,
        "description": form_data.get("event-description"),
        "address_id": address_id
    }
    # Status doesn't have to be set by insert_event, it will be set to "planned" by default in the database
    event_id = dbdata_event.create_event(event_data)
    
    # insert genres
    genre_ids = [int(g) for g in request.form.getlist("genres")]
    save_event_genres(event_id, genre_ids)
    
    return event_id  # Return the event_id for redirecting to the event detail page
    

def save_event_genres(event_id, genre_ids):
    dbdata_eventgenre.create_multiple_eventgenres(event_id, genre_ids)

def get_event_details(event_id, current_user_id=None):
    return dbdata_event.get_event_details(event_id, current_user_id)

def validate_event(form_data):
    errors = {}
    name = form_data.get("event-name", "").strip()

    if not name:
        errors["name"] = "Bitte gib einen Namen ein."
    elif dbdata_event.event_name_exists(name):
        errors["name"] = "Eine Veranstaltung mit diesem Namen gibt es bereits."

    address_fields = ["address-street", "address-building-no", "address-zip", "address-city", "address-country"]
    if not all(form_data.get(field, "").strip() for field in address_fields):
        errors["location"] = "Bitte wähle eine Adresse aus der Liste aus."

    return errors