from django.urls import path
from app import views

urlpatterns = [
    path('',           views.index,          name='index'),
    path('login/',     views.login_view,      name='login'),
    path('logout/',    views.logout_view,     name='logout'),
    path('register/',  views.register_view,   name='register'),
    path('search/',    views.search_view,     name='search'),
    path('profile/',   views.profile_view,    name='profile'),
    path('file/',      views.file_view,       name='file'),
    path('ping/',      views.ping_view,       name='ping'),
    path('note/save/', views.save_note,       name='save_note'),
    path('note/load/', views.load_note,       name='load_note'),
    path('admin-panel/', views.admin_panel,   name='admin_panel'),
]
