from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Sum
from shortuuid.django_fields import ShortUUIDField

User = get_user_model()

# Create your models here.
class GiftPotModel(models.Model):
    gift_id = ShortUUIDField(
        length=6,
        max_length=6,
        alphabet="md_reza@19#25",
        primary_key=True,
    )
    product_image = models.URLField(null=True)
    product_name = models.CharField(max_length=255)
    product_describtion = models.TextField(null=True,blank=True)
    amount = models.DecimalField(decimal_places=2,default=0.00,max_digits=6,null=True,blank=True)
    product_website_link = models.URLField(null=True)
    total_contributed_amount = models.DecimalField(decimal_places=2,default=0.00,max_digits=6,null=True,blank=True)
    creator = models.ForeignKey(User,on_delete=models.CASCADE)
    created_on = models.DateTimeField(auto_now_add=True)
    stripe_email=models.CharField(null=True,blank=True,max_length=255)
    creator_stripe_account = models.CharField(null=True,blank=True,max_length=255)
    def __str__(self):
        return f"GiftPot created by: {self.creator.username} for {self.product_name} "
    
    def update_total_contribution(self):
        total = self.contributions.aggregate(total=Sum('contributed_amount'))['total'] or 0
        self.total_contributed_amount = total
        self.save()
    
class GiftPotContributedList(models.Model):
    gift_pot = models.ForeignKey(GiftPotModel,on_delete=models.CASCADE,related_name="contributions")
    contributor = models.ForeignKey(User,on_delete=models.SET_NULL,null=True)
    contributed_amount = models.DecimalField(decimal_places=2,default=0.00,max_digits=6,null=True,blank=True)
    payment_success = models.BooleanField(default=False,null=True)
    donated_timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.contributor.username} has contributed {self.contributed_amount} for {self.gift_pot.product_name}"