from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Project, Task, ProjectMembership
from .pbac import require_policy

class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,min_length=8)
    class Meta: model=User; fields=["id","username","email","password"]
    def create(self,validated_data): return User.objects.create_user(**validated_data)

class ProjectSerializer(serializers.ModelSerializer):
    owner_name=serializers.CharField(source="owner.username",read_only=True)
    class Meta: model=Project; fields=["id","name","description","owner","owner_name","status","created_at","updated_at"]; read_only_fields=["owner","created_at","updated_at"]
    def create(self,validated_data): return Project.objects.create(owner=self.context["request"].user,**validated_data)

class TaskSerializer(serializers.ModelSerializer):
    assignee_name=serializers.CharField(source="assignee.username",read_only=True)
    class Meta: model=Task; fields=["id","project","title","description","assignee","assignee_name","created_by","status","priority","due_date","created_at","updated_at"]; read_only_fields=["created_by","created_at","updated_at"]
    def validate(self,attrs):
        project=attrs.get("project",getattr(self.instance,"project",None))
        if project:
            require_policy(self.context["request"].user,"task.create" if self.instance is None else "task.update",project)
            assignee=attrs.get("assignee",getattr(self.instance,"assignee",None))
            if assignee and not ProjectMembership.objects.filter(project=project,user=assignee).exists() and project.owner_id!=assignee.id:
                raise serializers.ValidationError({"assignee":"Assignee must belong to this project."})
        return attrs
    def create(self,validated_data): return Task.objects.create(created_by=self.context["request"].user,**validated_data)
