from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from core import views

urlpatterns = [
    path("", views.home, name="home"),
    path("kirish/", auth_views.LoginView.as_view(redirect_authenticated_user=True), name="kirish"),
    path("chiqish/", auth_views.LogoutView.as_view(), name="chiqish"),
    path("royxatdan-otish/", views.royxatdan_otish, name="royxat"),
    path("demo/", views.demo, name="demo"),
    path("olimpiada/<int:pk>/", views.olimpiada, name="olimpiada"),
    path("olimpiada/<int:pk>/holat/", views.holat, name="holat"),
    path("olimpiada/<int:pk>/boshlash/", views.boshlash, name="boshlash"),
    path("olimpiada/<int:pk>/test/", views.test, name="test"),
    path("olimpiada/<int:pk>/javob/", views.javob, name="javob"),
    path("olimpiada/<int:pk>/yakunlash/", views.yakunlash, name="yakunlash"),
    path("olimpiada/<int:pk>/natija/", views.natija, name="natija"),
    path("admin/", admin.site.urls),
]
