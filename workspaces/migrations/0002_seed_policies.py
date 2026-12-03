from django.db import migrations
POLICIES=[("project.update","owner","Only the project owner can edit project details"),("project.delete","owner","Only the project owner can delete a project"),("member.add","owner","Only the project owner can add members"),("task.create","owner","Project owners can create tasks"),("task.create","member","Project members can create tasks"),("task.update","owner","Project owners can edit tasks"),("task.update","member","Project members can edit tasks"),("task.delete","owner","Project owners can delete tasks"),("task.status","owner","Project owners can update task status"),("task.status","member","Project members can update task status"),("task.status","assignee","Task assignees can update task status")]
def seed(apps,schema_editor):
 Policy=apps.get_model("workspaces","Policy")
 for action,scope,description in POLICIES: Policy.objects.get_or_create(action=action,subject_scope=scope,defaults={"description":description})
def unseed(apps,schema_editor): apps.get_model("workspaces","Policy").objects.all().delete()
class Migration(migrations.Migration):
 dependencies=[("workspaces","0001_initial")]
 operations=[migrations.RunPython(seed,unseed)]
