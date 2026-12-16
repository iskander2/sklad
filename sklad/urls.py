from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path(
    "login/",
    auth_views.LoginView.as_view(
        template_name="sklad/login.html"
    ),
    name="login"
    ),
    path("register/", views.register, name="register"),
    path("", views.warehouse, name="warehouse"),
    path("add-stock/<int:variant_id>/", views.add_stock, name="add_stock"),
    path(
    "sell-stock/<int:variant_id>/",
    views.sell_stock,
    name="sell_stock"),
    path("add-product/", views.add_product, name="add_product"),
    path(
    "product/<int:product_id>/history/",
    views.product_history,
    name="product_history"
),path(
    "product/<int:product_id>/edit/",
    views.edit_product,
    name="edit_product"
),path(
    "product/<int:product_id>/add-variant/",
    views.add_variant,
    name="add_variant"
),path(
    "variant/<int:variant_id>/edit/",
    views.edit_variant,
    name="edit_variant"
),path(
    "variant/<int:variant_id>/delete/",
    views.delete_variant,
    name="delete_variant"
),path(
    "logout/",
    auth_views.LogoutView.as_view(),
    name="logout"
),
]
