from rest_framework.routers import DefaultRouter
from django.urls import path,include
from .api import RegisterAPI,ProjectViewSet,TaskViewSet
router=DefaultRouter(); router.register("projects",ProjectViewSet,basename="project"); router.register("tasks",TaskViewSet,basename="task")
urlpatterns=[path("auth/register/",RegisterAPI.as_view(),name="register"),path("",include(router.urls))]
