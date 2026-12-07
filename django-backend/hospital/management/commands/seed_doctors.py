
import os
from datetime import time
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from hospital.models import Doctor, DoctorSchedule, Role, User

DOCTORS = [
    {
        "email": "aarav.sharma@example.com",
        "full_name": "Dr. Aarav Sharma",
        "specialty": "Cardiology",
        "qualification": "MBBS, MD, DM Cardiology",
        "experience": 12,
        "bio": "Specializes in cardiovascular diseases, hypertension and preventive cardiac care.",
        "consultation_fee": 800,
        "start_time": time(9, 0),
        "end_time": time(13, 0),
    },
    {
        "email": "priya.mehta@example.com",
        "full_name": "Dr. Priya Mehta",
        "specialty": "Dermatology",
        "qualification": "MBBS, MD Dermatology",
        "experience": 8,
        "bio": "Specializes in skin disorders, acne treatment and dermatological care.",
        "consultation_fee": 600,
        "start_time": time(10, 0),
        "end_time": time(16, 0),
    },
    {
        "email": "rahul.verma@example.com",
        "full_name": "Dr. Rahul Verma",
        "specialty": "Orthopaedics",
        "qualification": "MBBS, MS Orthopaedics",
        "experience": 15,
        "bio": "Experienced in joint disorders, sports injuries and musculoskeletal rehabilitation.",
        "consultation_fee": 900,
        "start_time": time(9, 0),
        "end_time": time(15, 0),
    },
    {
        "email": "neha.gupta@example.com",
        "full_name": "Dr. Neha Gupta",
        "specialty": "Neurology",
        "qualification": "MBBS, MD, DM Neurology",
        "experience": 10,
        "bio": "Specializes in neurological disorders, migraines and epilepsy.",
        "consultation_fee": 1000,
        "start_time": time(11, 0),
        "end_time": time(17, 0),
    },
    {
        "email": "vikram.singh@example.com",
        "full_name": "Dr. Vikram Singh",
        "specialty": "General Medicine",
        "qualification": "MBBS, MD General Medicine",
        "experience": 7,
        "bio": "Provides primary healthcare, preventive care and chronic disease management.",
        "consultation_fee": 400,
        "start_time": time(9, 0),
        "end_time": time(17, 0),
    },
    {
        "email": "ananya.patel@example.com",
        "full_name": "Dr. Ananya Patel",
        "specialty": "Paediatrics",
        "qualification": "MBBS, MD Paediatrics",
        "experience": 9,
        "bio": "Specializes in child healthcare, growth monitoring and childhood illnesses.",
        "consultation_fee": 600,
        "start_time": time(10, 0),
        "end_time": time(14, 0),
    },
    {
        "email": "rohan.kapoor@example.com",
        "full_name": "Dr. Rohan Kapoor",
        "specialty": "ENT",
        "qualification": "MBBS, MS ENT",
        "experience": 11,
        "bio": "Treats ear, nose and throat disorders, allergies and sinus conditions.",
        "consultation_fee": 700,
        "start_time": time(9, 0),
        "end_time": time(14, 0),
    },
    {
        "email": "ishita.rao@example.com",
        "full_name": "Dr. Ishita Rao",
        "specialty": "Ophthalmology",
        "qualification": "MBBS, MS Ophthalmology",
        "experience": 6,
        "bio": "Specializes in eye examinations, vision disorders and preventive eye care.",
        "consultation_fee": 500,
        "start_time": time(10, 0),
        "end_time": time(15, 0),
    },
    {
        "email": "aditya.joshi@example.com",
        "full_name": "Dr. Aditya Joshi",
        "specialty": "Gastroenterology",
        "qualification": "MBBS, MD, DM Gastroenterology",
        "experience": 14,
        "bio": "Specializes in digestive disorders, liver diseases and gastrointestinal care.",
        "consultation_fee": 900,
        "start_time": time(11, 0),
        "end_time": time(16, 0),
    },
    {
        "email": "kavya.shah@example.com",
        "full_name": "Dr. Kavya Shah",
        "specialty": "Gynaecology",
        "qualification": "MBBS, MS Obstetrics and Gynaecology",
        "experience": 13,
        "bio": "Provides women's healthcare, reproductive health and prenatal consultations.",
        "consultation_fee": 800,
        "start_time": time(9, 0),
        "end_time": time(15, 0),
    },
]

WORKING_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
]


class Command(BaseCommand):

    help = "Initialize demo doctors and their weekly schedules"

    @transaction.atomic
    def handle(self, *args, **options):

        password = os.environ.get("DEMO_DOCTOR_PASSWORD")

        if not password:
            raise CommandError(
                "DEMO_DOCTOR_PASSWORD environment variable is required."
            )

        try:
            doctor_role = Role.objects.get(code="DOCTOR")
        except Role.DoesNotExist as err:
            raise CommandError(
                "DOCTOR role does not exist. Run seed_roles first."
            ) from err

        doctors_created = 0
        schedules_created = 0

        for data in DOCTORS:

            # Step 1: Create the user account
            user = User.objects.filter(
                email=data["email"]
            ).first()

            if user is None:
                user = User.objects.create_user(
                    email=data["email"],
                    password=password,
                    role=doctor_role,
                )

            elif user.role_id != doctor_role.id:
                raise CommandError(
                    f"Email {data['email']} belongs to a non-doctor user."
                )

            # Step 2: Create the doctor profile
            doctor, created = Doctor.objects.get_or_create(
                user=user,
                defaults={
                    "full_name": data["full_name"],
                    "specialty": data["specialty"],
                    "qualification": data["qualification"],
                    "experience": data["experience"],
                    "bio": data["bio"],
                    "consultation_fee": Decimal(
                        str(data["consultation_fee"])
                    ),
                    "status": "active",
                },
            )

            if created:
                doctors_created += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created doctor: {doctor.full_name}"
                    )
                )
            else:
                self.stdout.write(
                    f"Doctor already exists: {doctor.full_name}"
                )

            # Step 3: Create weekly schedules
            for day in WORKING_DAYS:

                if DoctorSchedule.objects.filter(
                    doctor=doctor,
                    day_of_week=day,
                ).exists():
                    continue

                DoctorSchedule.objects.create(
                    doctor=doctor,
                    day_of_week=day,
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    status="active",
                )

                schedules_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                "\nDoctor initialization completed successfully."
            )
        )

        self.stdout.write(
            f"New doctors created: {doctors_created}"
        )

        self.stdout.write(
            f"New schedules created: {schedules_created}"
        )
