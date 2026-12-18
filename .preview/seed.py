# .preview/seed.py: seed data for a preview, run once by up.sh through `manage.py shell`.
import time

from django.db import transaction

from plane.db.models import User, Workspace, WorkspaceMember
from plane.license.models import Instance, InstanceAdmin
from plane.bgtasks.dummy_data_task import create_dummy_data

for _ in range(180):  # the api container registers the instance once migrations are in
    if Instance.objects.exists():
        break
    time.sleep(1)
instance = Instance.objects.last()

user, _ = User.objects.get_or_create(email="demo@acme.test", defaults={"username": "demo", "first_name": "Demo", "display_name": "demo"})
user.set_password("preview-demo-1217")  # test login for the throwaway preview database
user.is_active = True
user.is_password_autoset = False
user.is_onboarded = True
user.save()
InstanceAdmin.objects.get_or_create(user=user, instance=instance, role=20)
instance.is_setup_done = True
instance.save()

if not Workspace.objects.filter(slug="acme").exists():
    with transaction.atomic():  # all of the seed or none of it
        workspace = Workspace.objects.create(slug="acme", name="Acme", owner=user)
        WorkspaceMember.objects.create(workspace=workspace, member=user, role=20)
        create_dummy_data(slug="acme", email=user.email, members=[], issue_count=40, cycle_count=3,
                          module_count=6, pages_count=3, intake_issue_count=3)
print("seeded", Workspace.objects.count(), "workspace(s)")
