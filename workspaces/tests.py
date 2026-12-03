import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from .models import Project,Task,Policy
from .pbac import PolicyEngine

@pytest.mark.django_db
def test_owner_can_create_project_and_see_it():
 user=User.objects.create_user(username="owner",password="StrongPass123!")
 client=APIClient(); client.force_authenticate(user=user)
 response=client.post("/api/projects/",{"name":"Website Revamp","description":"Launch a refreshed website"},format="json")
 assert response.status_code==201
 assert response.data["name"]=="Website Revamp"

@pytest.mark.django_db
def test_assignee_can_update_task_status():
 owner=User.objects.create_user(username="owner",password="StrongPass123!")
 assignee=User.objects.create_user(username="assignee",password="StrongPass123!")
 project=Project.objects.create(name="Demo",owner=owner)
 from .models import ProjectMembership
 ProjectMembership.objects.create(project=project,user=assignee)
 task=Task.objects.create(project=project,title="Write tests",created_by=owner,assignee=assignee)
 assert PolicyEngine.allowed(assignee,"task.status",task)

@pytest.mark.django_db
def test_unrelated_user_is_denied():
 owner=User.objects.create_user(username="owner",password="StrongPass123!")
 stranger=User.objects.create_user(username="stranger",password="StrongPass123!")
 project=Project.objects.create(name="Private",owner=owner)
 assert not PolicyEngine.allowed(stranger,"task.create",project)
