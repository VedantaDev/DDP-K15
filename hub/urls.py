from django.urls import path
from .views import auth_views, main_views, profile_views, search_views, sso_views

urlpatterns = [
    path("", main_views.index_view, name="index"),
    path("set-language/<str:lang>/", main_views.set_language_view, name="set_language"),
    path("request-material/", main_views.request_material_view, name="request_material"),
    path("profile/", profile_views.profile_view, name="profile"),
    path("accounts/sso/login/", sso_views.sso_login_view, name="sso_login"),
    path("accounts/sso/callback/", sso_views.sso_callback_view, name="sso_callback"),
    path("register/", auth_views.register_view, name="register"),
    path("verify-otp/", auth_views.verify_otp_view, name="verify_otp"),
    path("login/", auth_views.login_view, name="login"),
    path("logout/", auth_views.logout_view, name="logout"),
    path("upload/", auth_views.upload_resource_view, name="upload_resource"),
    path("resource/<int:pk>/", search_views.resource_detail_view, name="resource_detail"),
    path(
        "resource/<int:pk>/bookmark/",
        profile_views.toggle_bookmark_view,
        name="toggle_bookmark",
    ),
    path(
        "resource/<int:pk>/preview/",
        search_views.resource_pdf_preview_view,
        name="resource_pdf_preview",
    ),
    path(
        "resource/<int:pk>/download/",
        search_views.resource_pdf_download_view,
        name="resource_pdf_download",
    ),
]
