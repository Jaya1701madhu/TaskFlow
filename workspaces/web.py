from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from django.db.models import Q,Count
from .models import Project,Task,ProjectMembership
from .pbac import PolicyEngine

@login_required
def dashboard(request):
    projects=Project.objects.filter(Q(owner=request.user)|Q(memberships__user=request.user)).distinct()
    tasks=Task.objects.filter(project__in=projects)
    stats={"total_projects":projects.count(),"active_projects":projects.filter(status="active").count(),"total_tasks":tasks.count(),"completed_tasks":tasks.filter(status="done").count(),"pending_tasks":tasks.exclude(status="done").count()}
    return render(request,"dashboard.html",{"stats":stats,"projects":projects[:5]})

def register(request):
    if request.method=="POST":
        form=UserCreationForm(request.POST)
        if form.is_valid(): user=form.save(); login(request,user); return redirect("dashboard")
    else: form=UserCreationForm()
    return render(request,"auth.html",{"form":form,"title":"Create your account","submit":"Register","other_url":"login","other_text":"Already registered? Sign in"})

def project_list(request):
    projects=Project.objects.filter(Q(owner=request.user)|Q(memberships__user=request.user)).distinct()
    return render(request,"projects.html",{"projects":projects})

def project_detail(request,pk):
    project=get_object_or_404(Project.objects.filter(Q(owner=request.user)|Q(memberships__user=request.user)).distinct(),pk=pk)
    if request.method=="POST":
        if not PolicyEngine.allowed(request.user,"task.create",project): messages.error(request,"You cannot create tasks for this project.")
        elif request.POST.get("title"):
            assignee=None
            username=request.POST.get("assignee","").strip()
            if username:
                from django.contrib.auth.models import User
                assignee=User.objects.filter(username=username).first()
                if assignee and assignee != project.owner and not ProjectMembership.objects.filter(project=project,user=assignee).exists():
                    messages.error(request,"Assignee must be a project member or owner.")
                    return redirect("project-detail",pk=pk)
                if not assignee:
                    messages.error(request,"No user found with that username.")
                    return redirect("project-detail",pk=pk)
            Task.objects.create(project=project,title=request.POST["title"],description=request.POST.get("description",""),assignee=assignee,created_by=request.user,priority=request.POST.get("priority","medium"))
            messages.success(request,"Task created successfully.")
        return redirect("project-detail",pk=pk)
    tasks=project.tasks.select_related("assignee")
    return render(request,"project_detail.html",{"project":project,"tasks":tasks,"can_create":PolicyEngine.allowed(request.user,"task.create",project)})

def task_detail(request,pk):
    task=get_object_or_404(Task.objects.filter(Q(project__owner=request.user)|Q(project__memberships__user=request.user)).distinct(),pk=pk)
    if request.method=="POST":
        if PolicyEngine.allowed(request.user,"task.status",task) and request.POST.get("status") in dict(Task.STATUS_CHOICES):
            task.status=request.POST["status"]; task.save(update_fields=["status","updated_at"]); messages.success(request,"Task status updated.")
        else: messages.error(request,"You are not allowed to update this task.")
        return redirect("task-detail",pk=pk)
    return render(request,"task_detail.html",{"task":task,"can_update":PolicyEngine.allowed(request.user,"task.status",task)})
