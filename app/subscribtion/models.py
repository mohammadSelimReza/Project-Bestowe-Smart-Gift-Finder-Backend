from django.db import models

from app.accounts.models import User

# Create your models here.
# models.py

class SubscriptionPlan(models.Model):
    PLAN_TYPE_CHOICES = [
        ('Free', 'Free'),
        ('Monthly', 'Monthly'),
        ('Yearly', 'Yearly'),
    ]

    package_id = models.CharField(max_length=20, unique=True)
    amount = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    type = models.CharField(max_length=20, choices=PLAN_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=[('Active', 'Active'), ('Inactive', 'Inactive')], default='Active')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.package_id} - {self.type} ({self.amount}$)"


class UserSubscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True, related_name="subscriptions")
    
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} -> {self.plan.type}"


class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="payments")
    subscription = models.ForeignKey(UserSubscription, on_delete=models.SET_NULL, null=True, related_name="payments")
    
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(max_length=50, default="Stripe")
    transaction_id = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.email} - ${self.amount} on {self.payment_date}"
