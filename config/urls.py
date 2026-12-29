from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from core import views
from core import views_baza as bz
from core import views_bolimlar as b
from core import views_tolov as t

urlpatterns = [
    path("", views.home, name="home"),

    # Kirish: avval rol tanlanadi
    path("kirish/", views.rol_tanlash, name="kirish"),
    path("kirish/<str:rol>/", views.kirish, name="kirish_rol"),
    path("royxatdan-otish/", RedirectView.as_view(pattern_name="kirish", query_string=True), name="royxat"),
    path("royxatdan-otish/<str:rol>/", views.royxatdan_otish, name="royxat_rol"),
    path("chiqish/", auth_views.LogoutView.as_view(), name="chiqish"),

    # Olimpiada
    path("demo/", views.demo, name="demo"),
    path("olimpiada/<int:pk>/", views.olimpiada, name="olimpiada"),
    path("olimpiada/<int:pk>/rasm/", views.olimpiada_rasm, name="olimpiada_rasm"),
    path("savol/<int:pk>/rasm/", views.savol_rasm, name="savol_rasm"),
    path("olimpiada/<int:pk>/tolov/", t.tolov_sahifa, name="olimpiada_tolov"),
    path("tolov/<int:pk>/chek/", t.chek, name="tolov_chek"),
    path("telegram/webhook/", t.telegram_webhook, name="telegram_webhook"),
    path("olimpiada/<int:pk>/holat/", views.holat, name="holat"),
    path("olimpiada/<int:pk>/boshlash/", views.boshlash, name="boshlash"),
    path("olimpiada/<int:pk>/test/", views.test, name="test"),
    path("olimpiada/<int:pk>/javob/", views.javob, name="javob"),
    path("olimpiada/<int:pk>/yakunlash/", views.yakunlash, name="yakunlash"),
    path("olimpiada/<int:pk>/natija/", views.natija, name="natija"),

    # Testlar bazasi
    path("testlar-bazasi/", bz.baza, name="baza"),
    path("testlar-bazasi/<int:pk>/", bz.paket, name="paket"),
    path("testlar-bazasi/<int:pk>/tolov/", t.paket_tolov, name="paket_tolov"),
    path("testlar-bazasi/<int:pk>/holat/", bz.paket_holat, name="paket_holat"),

    # Shaxsiy kabinet va o'qituvchi bilan bog'lanish
    path("kabinet/", b.kabinet, name="kabinet"),
    path("kabinet/oqituvchi-tanlash/", b.oqituvchi_tanlash, name="oqituvchi_tanlash"),
    path("kabinet/sorovni-bekor-qilish/", b.sorovni_bekor_qilish, name="sorovni_bekor_qilish"),
    path("kabinet/oqituvchidan-ajralish/", b.oqituvchidan_ajralish, name="oqituvchidan_ajralish"),
    path("kabinet/sorov/<int:pk>/<str:amal>/", b.sorovga_javob, name="sorovga_javob"),
    path("kabinet/oquvchi/<int:pk>/chiqarish/", b.oquvchini_chiqarish, name="oquvchini_chiqarish"),
    path("sertifikat/<int:pk>/", b.sertifikat, name="sertifikat"),

    # Bo'limlar
    path("materiallar/", b.materiallar, name="materiallar"),
    path("materiallar/<int:pk>/", b.material, name="material"),
    path("videodarslar/", b.videodarslar, name="videodarslar"),
    path("reyting/", b.reyting, name="reyting"),
    path("tolov/", b.tolov, name="tolov"),

    path("admin/", admin.site.urls),
]
