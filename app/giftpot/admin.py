from django.contrib import admin

from app.giftpot.models import GiftPotContributedList, GiftPotModel


@admin.register(GiftPotModel)
class GiftPotModelAdmin(admin.ModelAdmin):
    list_display = ('gift_id', 'product_name', 'creator', 'amount', 'total_contributed_amount', 'created_on')
    list_filter = ('created_on',)
    search_fields = ('gift_id', 'product_name', 'creator__username')
    readonly_fields = ('gift_id', 'created_on', 'total_contributed_amount')
    date_hierarchy = 'created_on'


@admin.register(GiftPotContributedList)
class GiftPotContributedListAdmin(admin.ModelAdmin):
    list_display = ('gift_pot', 'contributor', 'contributed_amount', 'donated_timestamp')
    list_filter = ('donated_timestamp',)
    search_fields = ('gift_pot__product_name', 'contributor__username')
    readonly_fields = ('donated_timestamp',)
    autocomplete_fields = ('gift_pot', 'contributor')
