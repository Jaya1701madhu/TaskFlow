from django.conf import settings
from django.db import models
from django.utils import timezone

class Project(models.Model):
    STATUS_CHOICES=[("active","Active"),("on_hold","On hold"),("completed","Completed")]
    name=models.CharField(max_length=160)
    description=models.TextField(blank=True)
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="owned_projects")
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default="active",db_index=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta: ordering=["-created_at"]
    def __str__(self): return self.name

class ProjectMembership(models.Model):
    project=models.ForeignKey(Project,on_delete=models.CASCADE,related_name="memberships")
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="project_memberships")
    added_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["project","user"],name="unique_project_member")]
        indexes=[models.Index(fields=["user","project"],name="ws_projmem_user_idx")]

class Task(models.Model):
    STATUS_CHOICES=[("todo","To do"),("in_progress","In progress"),("done","Done")]
    PRIORITY_CHOICES=[("low","Low"),("medium","Medium"),("high","High")]
    project=models.ForeignKey(Project,on_delete=models.CASCADE,related_name="tasks")
    title=models.CharField(max_length=180)
    description=models.TextField(blank=True)
    assignee=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name="assigned_tasks")
    created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="created_tasks")
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default="todo",db_index=True)
    priority=models.CharField(max_length=10,choices=PRIORITY_CHOICES,default="medium")
    due_date=models.DateField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=["due_date","-created_at"]
        indexes=[models.Index(fields=["project","status"],name="workspaces_p_project_4f6d_idx"),models.Index(fields=["assignee","status"],name="workspaces_t_assigne_2f1c_idx")]
    def __str__(self): return self.title

class Policy(models.Model):
    """A policy grants an action when subject and resource attributes match."""
    SUBJECT_CHOICES=[("owner","Project owner"),("member","Project member"),("assignee","Task assignee"),("participant","Owner/member/assignee")]
    action=models.CharField(max_length=80,db_index=True)
    subject_scope=models.CharField(max_length=20,choices=SUBJECT_CHOICES)
    description=models.CharField(max_length=240,blank=True)
    is_active=models.BooleanField(default=True)
    class Meta: constraints=[models.UniqueConstraint(fields=["action","subject_scope"],name="unique_action_scope_policy")]
    def __str__(self): return f"{self.action}:{self.subject_scope}"

