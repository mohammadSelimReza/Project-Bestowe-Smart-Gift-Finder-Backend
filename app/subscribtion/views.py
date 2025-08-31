from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime, timedelta

from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.utils.timezone import now
from rest_framework import generics, permissions
from rest_framework.decorators import api_view
from rest_framework.response import Response

from app.accounts.models import User
from app.subscribtion.models import Payment, UserSubscription

from .models import Payment, SubscriptionPlan, User, UserSubscription
from .serializers import SubscriptionPlanSerializer


class SubscriptionPlanListCreateView(generics.ListCreateAPIView):
    queryset = SubscriptionPlan.objects.all().order_by('amount')
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.IsAdminUser]

class SubscriptionPlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SubscriptionPlan.objects.all()
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.IsAdminUser]

from django.db.models.functions import TruncMonth
from django.db.models import Sum, Count
from django.utils.timezone import now
from datetime import datetime
from calendar import monthrange
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Payment, UserSubscription, User


@api_view(["GET"])
def dashboard_stats(request):
    year_param = request.query_params.get("year")
    try:
        year = int(year_param) if year_param else now().year
    except ValueError:
        return Response({"error": "Invalid year format"}, status=400)

    # Month range: Jan to Dec for that year
    month_starts = [datetime(year, month, 1) for month in range(1, 13)]

    # Querysets
    payments = Payment.objects.filter(payment_date__year=year)
    subscriptions = UserSubscription.objects.filter(start_date__year=year)

    total_users = User.objects.count()
    total_subscribers = UserSubscription.objects.filter(is_active=True).count()
    total_sales = payments.aggregate(total=Sum('amount'))['total'] or 0

    # Monthly revenue aggregation
    revenue_qs = (
        payments.annotate(month=TruncMonth('payment_date'))
        .values('month')
        .annotate(total=Sum('amount'))
    )
    revenue_dict = {entry['month'].date(): entry['total'] for entry in revenue_qs}

    # Monthly subscriber aggregation
    subscriber_qs = (
        subscriptions.annotate(month=TruncMonth('start_date'))
        .values('month')
        .annotate(count=Count('id'))
    )
    subscriber_dict = {entry['month'].date(): entry['count'] for entry in subscriber_qs}

    # Build response
    revenue_monthly = []
    subscriber_growth = []

    for month in month_starts:
        revenue_monthly.append({
            "month": month.strftime("%b %Y"),
            "total": float(revenue_dict.get(month.date(), 0))
        })
        subscriber_growth.append({
            "month": month.strftime("%b %Y"),
            "count": subscriber_dict.get(month.date(), 0)
        })

    return Response({
        "year": year,
        "total_users": total_users,
        "total_subscribers": total_subscribers,
        "total_sales": float(total_sales),
        "revenue_monthly": revenue_monthly,
        "subscriber_growth": subscriber_growth
    })
