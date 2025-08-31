from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from app.accounts.views import account_management_view as user_views
from app.accounts.views import password_management_view as password_views
from app.accounts.views import profile_management_view as profile_views
from app.accounts.views import user_note_views as note_views
from app.chat import views as chat_views
from app.dashboard import views as admin_views
from app.giftpot import views as giftpot_view
from app.recommendation import views as recommendation_views
from app.subscribtion import views as subscribtion_views

urlpatterns = [
    # your existing URLs
    path("sign-up/",user_views.UserSignupView.as_view()),
    path("login/",user_views.LoginView.as_view()),
    path('profile/', profile_views.ProfileView.as_view()),
    path('delete-account/', user_views.DeleteUserView.as_view()),
    # 
    path("send-otp/",password_views.RequestOTPView.as_view()),
    path("verify-otp/",password_views.VerifyOTPView.as_view()),
    path("reset-password/",password_views.ResetPasswordView.as_view()),
    path("update-password/",password_views.ChangePasswordView.as_view()),
    # 
    path("product-lists/",recommendation_views.ShopifyProductView.as_view()),
    path("recommendations/products/lists/",recommendation_views.RecommendedProducts.as_view(),name="recommendations-products"),
    path("recommendations/single/product/",recommendation_views.SingleRecommendProduct.as_view(),name="single-recommendations-products"),
    # 
    path('privacy-policy/', admin_views.PrivacyPolicyView.as_view(), name='privacy-policy'),
    path('terms-and-conditions/', admin_views.TermsConditionsView.as_view(), name='terms-and-conditions'),
    path("help-and-support/",admin_views.contact_us),
    path('aboutus/', admin_views.AboutUsView.as_view(), name='about-us'),
    # 
    path("giftpot/create/", giftpot_view.CreateGiftPotView.as_view(), name="create-gift-pot"),
    path("giftpot/contribute/", giftpot_view.GiftPotContributeView.as_view(), name="contribute-gift-pot"),
    path("stripe/account/", giftpot_view.AddStripeEmail.as_view(), name="stripe-account"),
    path("stripe/webhook/", giftpot_view.StripeWebhookView.as_view(), name="stripe-webhook"),
    # path("giftpot/analytics/", giftpot_view.GiftPotAnalyticsAPIView.as_view(), name="giftpot-analytics"),
    # 
    path("chat/start/", chat_views.StartChatView.as_view(), name="chat-start"),
    path("chat/respond/", chat_views.ChatRespondView.as_view(), name="chat-respond"),
    # 
    # add stripe email:
    path("stripe/account/email/",giftpot_view.AddStripeEmail.as_view(),name="add_stripe_email"),
    path("giftpots/",giftpot_view.GiftPotListView.as_view(),name="see list"),
    path("giftpot/contribute/<str:gift_pot_id>/",giftpot_view.GiftPotContributeView.as_view(),name="contribute-amount"),
    # 
    # 
    # Admin:
    path('user-management/', admin_views.UserManagementListView.as_view(), name='user-list'),
    path('user-management/<int:pk>/', admin_views.UserManagementDeleteView.as_view(), name='user-delete'),
    path('admin-login/', admin_views.AdminLoginView.as_view(), name='admin-login'),
    # 
    path('api/subscription-plans/', subscribtion_views.SubscriptionPlanListCreateView.as_view(), name='subscription-plan-list-create'),
    path('api/subscription-plans/<int:pk>/', subscribtion_views.SubscriptionPlanDetailView.as_view(), name='subscription-plan-detail'),
    # 
    path('dashboard/', subscribtion_views.dashboard_stats),
    # 
    path('user-note/', note_views.UserNoteCreateView.as_view(), name='create-update-user-note'),
    path('user-note/retrieve/', note_views.UserNoteRetrieveView.as_view(), name='retrieve-user-note'),
    path('upcoming-notes/', note_views.UpcomingNotesView.as_view(), name='upcoming-notes'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
