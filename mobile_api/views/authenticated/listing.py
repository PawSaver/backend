from typing import Optional
from drf_yasg import openapi
from django.utils.decorators import method_decorator
from drf_yasg.utils import swagger_auto_schema, no_body
from django.db import transaction
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from pet_welfare.models import Listing, Profile, ListingPhoto
from mobile_api.utils import construct_response, construct_error, handle_validation_error, process_uploaded_image
from mobile_api.utils.swagger_definitions import COMMON_PARAMETERS, LOST_ONLY_PARAMETERS, CREATED_RESPONSE
from mobile_api.serializers import (AddAdoptionListingSerializer, AddLostListingSerializer, ListingListSerializer)
from mobile_api.messages import (UNKNOWN_ERROR, SHELTER_NOT_FOUND, LISTING_CREATED_SUCCESS, PROFILE_NOT_FOUND,
                                 LISTING_NOT_FOUND, UNAUTHORIZED_LISTING_DELETE, LISTING_DELETED_SUCCESS)

class CreateListingMixin:
    serializer_class = None
    listing_type = None

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]

    @transaction.atomic
    def _create_listing(self, request, data):
        profile = request.user.profile
        listing = Listing.objects.create(
            name=data.get("name"),
            type=data["type"],
            breed=data.get("breed"),
            birth_date=data.get("birth_date"),
            weight=data.get("weight"),
            gender=data.get("gender"),
            description=data.get("description"),
            listing_type=self.listing_type,
            status=Listing.PENDING,
            user=request.user,
        )

        if profile.is_shelter():
            shelter = profile.shelter_profile
            if not shelter:
                raise ValidationError({"detail": SHELTER_NOT_FOUND})
            listing.shelter = shelter
            listing.save(update_fields=["shelter"])

        return listing

    def _save_photos(self, listing, files):
        for i, raw_file in enumerate(files):
            adjusted = process_uploaded_image(
                instance=listing,
                image_field_name="tmp",
                image=raw_file,
                prefix="listing",
            )
            ListingPhoto.objects.create(
                listing=listing,
                image=adjusted,
                is_main=(i == 0),
            )
            
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        listing = self._create_listing(request, validated)

        files = request.FILES.getlist("photos")
        main_idx = int(validated.get("main_photo_index", 0 or 0))
        for idx, raw_file in enumerate(files):
            processed = process_uploaded_image(
                instance=listing,
                image_field_name="tmp",
                image=raw_file,
                prefix="listing",
            )
            ListingPhoto.objects.create(
                listing=listing,
                image=processed,
                is_main=(idx == main_idx),
            )

        return construct_response(
            message=LISTING_CREATED_SUCCESS,
            data={"id": listing.id},
            status=status.HTTP_201_CREATED,
        )
        
@method_decorator(
    name="post",
    decorator=swagger_auto_schema(
        # auto_schema=None,
        request_body=no_body,
        consumes=["multipart/form-data"],
        manual_parameters=COMMON_PARAMETERS,
        responses={201: CREATED_RESPONSE, 400: "Bad Request", 500: "Internal Server Error"},
    ),
)
class AddAdoptionListingView(CreateListingMixin, generics.CreateAPIView):
    serializer_class = AddAdoptionListingSerializer
    listing_type = Listing.ADOPTION

@method_decorator(
    name="post",
    decorator=swagger_auto_schema(
        # auto_schema=None,
        request_body=no_body,
        consumes=["multipart/form-data"],
        manual_parameters=COMMON_PARAMETERS + LOST_ONLY_PARAMETERS,
        responses={201: CREATED_RESPONSE, 400: "Bad Request", 500: "Internal Server Error"},
    ),
)
class AddLostListingView(CreateListingMixin, generics.CreateAPIView):
    serializer_class = AddLostListingSerializer
    listing_type = Listing.LOST
        
class GetMyAdoptionListingsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = ListingListSerializer

    def get_queryset(self):
        user = self.request.user
        # params = ListingFilterSerializer(data=self.request.query_params)
        # params.is_valid(raise_exception=True)
        # data = params.validated_data
        queryset = Listing.objects.filter(listing_type=Listing.ADOPTION, user=user)

        # if 'search' in data:
        #     queryset = queryset.filter()

        return queryset.order_by('-listing_date')

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.paginate_queryset(self.get_queryset())
            serializer = self.get_serializer(queryset, many=True)
            return construct_response(data=self.get_paginated_response(serializer.data).data)
        except ValidationError as e:
            return handle_validation_error(e)
        except Exception as e:
            print(e)
            return construct_error(message=UNKNOWN_ERROR, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetMyLostListingsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = ListingListSerializer

    def get_queryset(self):
        user = self.request.user
        # params = ListingFilterSerializer(data=self.request.query_params)
        # params.is_valid(raise_exception=True)
        # data = params.validated_data
        queryset = Listing.objects.filter(listing_type=Listing.LOST, user=user)

        # if 'search' in data:
        #     queryset = queryset.filter()

        return queryset.order_by('-listing_date')

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.paginate_queryset(self.get_queryset())
            serializer = self.get_serializer(queryset, many=True)
            return construct_response(data=self.get_paginated_response(serializer.data).data)
        except ValidationError as e:
            return handle_validation_error(e)
        except Exception as e:
            print(e)
            return construct_error(message=UNKNOWN_ERROR, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DeleteListingView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        try:
            listing = Listing.objects.get(id=id) # .first() , listing_type=Listing.ADOPTION
            if not listing:
                return construct_error(message=LISTING_NOT_FOUND, status=status.HTTP_404_NOT_FOUND)
            if listing.user != request.user:
                return construct_error(message=UNAUTHORIZED_LISTING_DELETE, status=status.HTTP_403_FORBIDDEN)
            
            listing.delete()
            return construct_response(message=LISTING_DELETED_SUCCESS, status=status.HTTP_200_OK)
        except Exception as e:
            print(e)
            return construct_error(message=UNKNOWN_ERROR, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
