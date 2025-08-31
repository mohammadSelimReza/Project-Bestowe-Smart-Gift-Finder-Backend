from django.db import models
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from app.giftpot.models import GiftPotContributedList


def update_total_contributed(gift_pot):
    total = gift_pot.contributions.aggregate(total=models.Sum('contributed_amount'))['total'] or 0
    gift_pot.total_contributed_amount = total
    gift_pot.save(update_fields=['total_contributed_amount'])

@receiver(post_save, sender=GiftPotContributedList)
def update_gift_pot_on_save(sender, instance, **kwargs):
    update_total_contributed(instance.gift_pot)

@receiver(post_delete, sender=GiftPotContributedList)
def update_gift_pot_on_delete(sender, instance, **kwargs):
    update_total_contributed(instance.gift_pot)
