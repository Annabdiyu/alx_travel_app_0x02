from rest_framework import serializers
from .models import Listing, Booking, Payment

class ListingSerializer(serializers.ModelSerializer):
    host_name = serializers.CharField(source='host.username', read_only=True)
    
    class Meta:
        model = Listing
        fields = '__all__'
        read_only_fields = ('host', 'created_at', 'updated_at')

class BookingSerializer(serializers.ModelSerializer):
    listing_title = serializers.CharField(source='listing.title', read_only=True)
    guest_name = serializers.CharField(source='guest.username', read_only=True)
    payment_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ('guest', 'created_at', 'updated_at')
    
    def get_payment_status(self, obj):
        payment = obj.payments.first()
        return payment.status if payment else 'NO_PAYMENT'
    
    def validate(self, data):
        if data['check_in_date'] >= data['check_out_date']:
            raise serializers.ValidationError("Check-out date must be after check-in date")
        return data

class PaymentSerializer(serializers.ModelSerializer):
    booking_details = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('internal_ref', 'created_at', 'updated_at')
    
    def get_booking_details(self, obj):
        return {
            'id': str(obj.booking.id),
            'listing_title': obj.booking.listing.title,
            'guest_name': obj.booking.guest.username,
            'check_in_date': obj.booking.check_in_date,
            'check_out_date': obj.booking.check_out_date,
            'total_price': str(obj.booking.total_price)
        }

class PaymentInitSerializer(serializers.Serializer):
    booking_id = serializers.UUIDField()
    
    def validate_booking_id(self, value):
        try:
            Booking.objects.get(id=value)
        except Booking.DoesNotExist:
            raise serializers.ValidationError("Invalid booking ID")
        return value

class PaymentVerifySerializer(serializers.Serializer):
    transaction_id = serializers.CharField(max_length=255)
