from rest_framework import serializers

from app.giftpot.models import GiftPotContributedList, GiftPotModel


class GiftPotModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = GiftPotModel
        fields = [
            "gift_id",
            "product_image",
            "product_name",
            "product_describtion",
            "amount",
            "product_website_link",
            "total_contributed_amount",
            "creator",
            "created_on",
            "stripe_email",
        ]
    
class GiftPotContributedSerializer(serializers.ModelSerializer):
    gift_pot = serializers.SerializerMethodField()
    def get_gift_pot(self,obj):
        return self.product_name
    
    class Meta:
        model = GiftPotContributedList
        fields = [
            "gift_pot",
            "contributor",
            "contributed_amount",
            "donated_timestamp",
        ]
        


class GiftPotCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = GiftPotModel
        fields = ['product_image', 'product_name', 'product_describtion', 'amount', 'product_website_link']

    def validate_amount(self, value):
        if value < 0:
            raise serializers.ValidationError("Amount must be non-negative.")
        return value
    
    
class GiftPotContributionSerializer(serializers.Serializer):
    gift_pot_id = serializers.CharField()
    contributed_amount = serializers.DecimalField(max_digits=6, decimal_places=2)

    def validate_contributed_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Contribution must be greater than 0.")
        return value

    def validate_gift_pot_id(self, value):
        if not GiftPotModel.objects.filter(gift_id=value).exists():
            raise serializers.ValidationError("Gift Pot not found.")
        return value