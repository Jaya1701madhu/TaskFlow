from django.contrib.auth.models import User
from django.db.models import Q, Count
from rest_framework import generics, viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from .models import Project, Task, ProjectMembership
from .serializers import RegisterSerializer, ProjectSerializer, TaskSerializer
from .pbac import require_policy

class RegisterAPI(generics.CreateAPIView):
    queryset=User.objects.all(); serializer_class=RegisterSerializer; permission_classes=[AllowAny]

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class=ProjectSerializer; permission_classes=[IsAuthenticated]; search_fields=["name","description"]; ordering_fields=["created_at","name"]; filterset_fields=["status"]
    def get_queryset(self):
        u=self.request.user
        return Project.objects.filter(Q(owner=u)|Q(memberships__user=u)).distinct().annotate(task_count=Count("tasks"))
    def perform_update(self,serializer): require_policy(self.request.user,"project.update",self.get_object()); serializer.save()
    def perform_destroy(self,instance): require_policy(self.request.user,"project.delete",instance); instance.delete()
    @action(detail=True,methods=["post"])
    def members(self,request,pk=None):
        project=self.get_object(); require_policy(request.user,"member.add",project)
        username=request.data.get("username")
        if not username: return Response({"detail":"username is required"},status=400)
        try: user=User.objects.get(username=username)
        except User.DoesNotExist: return Response({"detail":"User not found"},status=404)
        ProjectMembership.objects.get_or_create(project=project,user=user)
        return Response({"detail":"Member added"},status=201)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class=TaskSerializer; permission_classes=[IsAuthenticated]; search_fields=["title","description"]; ordering_fields=["due_date","created_at","priority"]; filterset_fields=["status","priority","project","assignee"]
    def get_queryset(self):
        u=self.request.user
        return Task.objects.filter(Q(project__owner=u)|Q(project__memberships__user=u)).select_related("project","assignee","created_by").distinct()
    def perform_destroy(self,instance): require_policy(self.request.user,"task.delete",instance); instance.delete()
    @action(detail=True,methods=["patch"])
    def status(self,request,pk=None):
        task=self.get_object(); require_policy(request.user,"task.status",task)
        new_status=request.data.get("status")
        if new_status not in dict(Task.STATUS_CHOICES): return Response({"detail":"Invalid status"},status=400)
        task.status=new_status; task.save(update_fields=["status","updated_at"])
        return Response(TaskSerializer(task,context={"request":request}).data)
