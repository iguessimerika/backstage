from database.organizer import dbdata_organizer, dbstruct_organizer


def create_organizer(user_id, company_name, first_name, last_name, bio, profile_picture_data, form_data):
    return dbdata_organizer.create_organizer(
        user_id=user_id,
        company_name=company_name,
        first_name=first_name,
        last_name=last_name,
        bio=bio,
        profile_picture_data=profile_picture_data,
        form_data=form_data,
    )


def get_organizer_profile_data(organizer_id):
    return dbdata_organizer.get_organizer_profile_data(organizer_id)


def get_organizer_image(organizer_id):
    return dbdata_organizer.get_organizer_image(organizer_id)


def get_organizer_by_userid(user_id):
    return dbdata_organizer.get_organizer_by_userid(user_id)


def init_organizer_db():
    dbstruct_organizer.init_organizer_struct()