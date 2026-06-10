from django.core.serializers import serialize
from rest_framework.decorators import api_view
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.request import  Request
from rest_framework.generics import GenericAPIView, ListCreateAPIView
from django.contrib.auth.models import Group
from .serializers import GroupSerializer



@api_view(["GET"])
def hello_world_view(request: Request) -> Response:
    return Response({"message": "Hello world!"})

class GroupsListView(ListCreateAPIView):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
