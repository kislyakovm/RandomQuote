from django.urls import path
from . import views

app_name = "quote"

urlpatterns = (
    [
        path("", views.random_quote_view, name="home"),
        path("add/", views.add_quote_view, name="add"),
        path("top/", views.top_quotes_view, name="top"),
    ]
)
