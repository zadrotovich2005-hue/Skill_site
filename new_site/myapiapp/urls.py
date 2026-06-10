from django.urls import path

from .views import *

app_name = 'myauth'
urlpatterns = [
    path("hello/", hello_world_view, name="hello"),
    path("groups/", GroupsListView.as_view(), name="groups"),
]

