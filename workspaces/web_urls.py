from django.urls import path
from django.contrib.auth import views as auth_views
from . import web
urlpatterns=[path("",web.dashboard,name="dashboard"),path("register/",web.register,name="register"),path("login/",auth_views.LoginView.as_view(template_name="auth.html",extra_context={"title":"Welcome back","submit":"Sign in","other_url":"register","other_text":"New here? Create an account"}),name="login"),path("logout/",auth_views.LogoutView.as_view(),name="logout"),path("projects/",web.project_list,name="project-list"),path("projects/<int:pk>/",web.project_detail,name="project-detail"),path("tasks/<int:pk>/",web.task_detail,name="task-detail")]
