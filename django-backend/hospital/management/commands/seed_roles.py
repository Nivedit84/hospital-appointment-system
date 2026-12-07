from django.core.management.base import BaseCommand

from hospital.models import Role


class Command(BaseCommand):
    help = "Initialize required application roles"

    def handle(self, *args, **options):
        roles = [
            {
                "code": "PATIENT",
                "name": "Patient",
                "description": "Patient role",
            },
            {
                "code": "DOCTOR",
                "name": "Doctor",
                "description": "Doctor role",
            },
        ]

        for role in roles:
            obj, created = Role.objects.get_or_create(
                code=role["code"],
                defaults={
                    "name": role["name"],
                    "description": role["description"],
                },
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(f"Created role: {obj.code}")
                )
            else:
                self.stdout.write(f"Role already exists: {obj.code}")

        self.stdout.write(
            self.style.SUCCESS("Role initialization completed")
        )