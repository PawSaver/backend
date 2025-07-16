from rest_framework import serializers
from pet_welfare.models import Listing
from mobile_api.messages import LONGITUDE_LATITUDE_SHOULD_BE_SET
from pet_welfare.models.listing_photo import MAX_LISTING_PHOTOS

class _ListingPhotoMixin(serializers.Serializer):
    photos = serializers.ListField(
        child=serializers.ImageField(),
        required=False,
        allow_empty=False,
        max_length=MAX_LISTING_PHOTOS,
        write_only=True,
    )
    main_photo_index = serializers.IntegerField(
        required=False,
        min_value=0,
        help_text="Index in the *photos* array that should become `is_main=True` "
                  "(defaults to 0 – the first image).",
    )

    def validate(self, data):
        photos = data.get("photos")
        main_idx = data.get("main_photo_index", 0)
        if photos:
            if not 0 <= main_idx < len(photos):
                raise serializers.ValidationError(
                    {"main_photo_index": "Must point to one of the uploaded images."}
                )
        return data

class AddAdoptionListingSerializer(_ListingPhotoMixin, serializers.Serializer):
    name = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=100)
    type = serializers.ChoiceField(choices=Listing.ANIMAL_TYPE_CHOICES)
    breed = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=100)
    birth_date = serializers.DateField(required=False, allow_null=True)
    weight = serializers.FloatField(required=False, allow_null=True)
    gender = serializers.ChoiceField(choices=Listing.GENDER_CHOICES, required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    is_vaccinated = serializers.BooleanField(required=False, default=False)

class AddLostListingSerializer(_ListingPhotoMixin, serializers.Serializer):
    name = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=100)
    type = serializers.ChoiceField(choices=Listing.ANIMAL_TYPE_CHOICES)
    breed = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=100)
    birth_date = serializers.DateField(required=False, allow_null=True)
    weight = serializers.FloatField(required=False, allow_null=True)
    gender = serializers.ChoiceField(choices=Listing.GENDER_CHOICES, required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    is_vaccinated = serializers.BooleanField(required=False, default=False)

    last_seen_location_longitude = serializers.DecimalField(required=False, max_digits=9, decimal_places=6)
    last_seen_location_latitude = serializers.DecimalField(required=False, max_digits=9, decimal_places=6)
    last_seen_date = serializers.DateField(required=False, allow_null=True)

    def validate(self, data):
        data = super().validate(data)
        lon, lat = data.get("last_seen_location_longitude"), data.get("last_seen_location_latitude")
        if (lon is None) ^ (lat is None): # XOR → only one of them provided
            raise serializers.ValidationError(LONGITUDE_LATITUDE_SHOULD_BE_SET)
        return data
    
class ListingListSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()
    main_photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Listing
        fields = [
            'id', 'name', 'age', 'type', 'breed', 'description', 'main_photo_url'
        ]

    def get_age(self, obj):
        return obj.get_animal_age()

    def get_main_photo_url(self, obj):
        return obj.get_main_photo_url()
