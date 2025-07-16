from drf_yasg import openapi
from pet_welfare.models.listing_photo import MAX_LISTING_PHOTOS
from pet_welfare.models import Listing

COMMON_PARAMETERS = [
    openapi.Parameter(
        name="photos",
        in_=openapi.IN_FORM,
        type=openapi.TYPE_FILE,
        description=(
            "Up to %d images ↔ use the **photos** key multiple times "
            "(`photos=dog.jpg&photos=dog2.jpg`)." % MAX_LISTING_PHOTOS
        ),
        required=False,
        collectionFormat="multi",
    ),
    openapi.Parameter(
        name="main_photo_index",
        in_=openapi.IN_FORM,
        type=openapi.TYPE_INTEGER,
        description="0‑based index inside *photos* that becomes **is_main = true** "
                    "(defaults to 0).",
        required=False,
    ),
    openapi.Parameter("name",        openapi.IN_FORM, type=openapi.TYPE_STRING,
                      description="Pet name", required=False),
    openapi.Parameter("type",        openapi.IN_FORM, type=openapi.TYPE_STRING,
                      enum=[choice for choice, _ in Listing.ANIMAL_TYPE_CHOICES],
                      description="Animal type", required=True),
    openapi.Parameter("breed",       openapi.IN_FORM, type=openapi.TYPE_STRING,
                      description="Breed", required=False),
    openapi.Parameter("birth_date",  openapi.IN_FORM, type=openapi.TYPE_STRING,
                      format=openapi.FORMAT_DATE,
                      description="YYYY‑MM‑DD", required=False),
    openapi.Parameter("weight",      openapi.IN_FORM, type=openapi.TYPE_NUMBER,
                      format=openapi.FORMAT_FLOAT,
                      description="Weight in kg", required=False),
    openapi.Parameter("gender",      openapi.IN_FORM, type=openapi.TYPE_STRING,
                      enum=[choice for choice, _ in Listing.GENDER_CHOICES],
                      description="Gender", required=False),
    openapi.Parameter("description", openapi.IN_FORM, type=openapi.TYPE_STRING,
                      description="Free‑text description", required=False),
    openapi.Parameter("is_vaccinated", openapi.IN_FORM, type=openapi.TYPE_BOOLEAN,
                      description="Vaccination flag", required=False, default=False),
]

LOST_ONLY_PARAMETERS = [
    openapi.Parameter(
        "last_seen_location_longitude", openapi.IN_FORM,
        type=openapi.TYPE_NUMBER, format=openapi.FORMAT_FLOAT,
        description="Longitude (DDD.DDDDDD)", required=False),
    openapi.Parameter(
        "last_seen_location_latitude",  openapi.IN_FORM,
        type=openapi.TYPE_NUMBER, format=openapi.FORMAT_FLOAT,
        description="Latitude (DD.DDDDDD)", required=False),
    openapi.Parameter(
        "last_seen_date", openapi.IN_FORM,
        type=openapi.TYPE_STRING, format=openapi.FORMAT_DATE,
        description="Date the pet was last seen (YYYY‑MM‑DD)", required=False),
]

CREATED_RESPONSE = openapi.Response(
    description="Listing created",
    schema=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={
            "id": openapi.Schema(type=openapi.TYPE_INTEGER)
        },
    ),
)
