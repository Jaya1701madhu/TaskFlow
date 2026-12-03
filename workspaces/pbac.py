from .models import Policy, ProjectMembership

class PolicyEngine:
    """PBAC: evaluates user attributes, requested action and resource relationships."""
    @staticmethod
    def allowed(user, action, resource):
        if not user or not user.is_authenticated: return False
        project = resource if hasattr(resource, "memberships") else getattr(resource, "project", None)
        if project is None: return False
        is_owner = project.owner_id == user.id
        is_member = ProjectMembership.objects.filter(project=project,user=user).exists()
        is_assignee = getattr(resource,"assignee_id",None) == user.id
        scopes=set()
        if is_owner: scopes.add("owner")
        if is_member: scopes.add("member")
        if is_assignee: scopes.add("assignee")
        if is_owner or is_member or is_assignee: scopes.add("participant")
        policies=Policy.objects.filter(action=action,is_active=True,subject_scope__in=scopes)
        return policies.exists()

def require_policy(user, action, resource):
    if not PolicyEngine.allowed(user,action,resource):
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("You do not have permission to perform this action.")
