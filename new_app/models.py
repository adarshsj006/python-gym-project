# models.py (Complete and Corrected)
import re
from datetime import date
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
import uuid
from django.utils import timezone

from django.contrib.auth import get_user_model
from django.utils.timezone import now


# ==========================================
# CUSTOM USER MODEL
# ==========================================
class Login(AbstractUser):
    is_client = models.BooleanField(default=False)
    is_trainer = models.BooleanField(default=False)


# ==========================================
# TRAINER MODEL
# ==========================================
class Trainer(models.Model):
    user = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='Trainer')
    Name = models.CharField(max_length=50)
    Email = models.EmailField()
    Phone_number = models.CharField(max_length=10)
    Profile_image = models.ImageField(upload_to='trainer/')
    joined_at = models.DateTimeField(auto_now_add=True)
    specialization = models.CharField(max_length=200, default=0)
    experience_years = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.Name


# ==========================================
# USER MODEL
# ==========================================
class User(models.Model):
    user = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='User')
    Name = models.CharField(max_length=50)
    Email = models.EmailField()
    Phone_number = models.CharField(max_length=10)
    Profile_image = models.ImageField(upload_to='user/')
    joined_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return self.Name


# ==========================================
# MEMBERSHIP PLAN
# ==========================================
class MembershipPlan(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200, null=True, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration_days = models.IntegerField(default=30)
    warning_days = models.IntegerField(default=5)

    def __str__(self):
        return self.name


# ==========================================
# SCHEDULE
# ==========================================
class Schedule(models.Model):
    SESSION_TYPE = [
        ('pt', 'Personal Training'),
        ('group', 'Group Training'),
    ]

    PT_CATEGORIES = [
        ('personal_training', '🎯 Personal Training'),
        ('cardio', '🏃 Self-Guided Cardio'),
        ('strength', '🏋️ Strength Training'),
        ('recovery', '🧘 Recovery & Wellness'),
        ('one_on_one', 'One-on-One Personal Training'),
        ('customized_workout', 'Customized Workout Plans'),
        ('weight_loss', 'Weight Loss Programs'),
        ('muscle_gain', 'Muscle Gain Programs'),
        ('strength_plans', 'Strength Training Plans'),
        ('treadmill', 'Treadmill'),
        ('elliptical', 'Elliptical'),
        ('stationary_bike', 'Stationary Bike'),
        ('rowing_machine', 'Rowing Machine'),
        ('stair_climber', 'Stair Climber'),
        ('free_weights', 'Free Weights (Dumbbells, Barbells)'),
        ('machine_based', 'Machine-Based Training'),
        ('resistance_band', 'Resistance Band Training'),
        ('powerlifting', 'Powerlifting / Olympic Lifting'),
        ('stretching', 'Stretching Sessions'),
        ('foam_rolling', 'Foam Rolling'),
        ('mobility', 'Mobility Training'),
        ('rehab', 'Physio-guided Rehab Exercises'),
    ]

    GROUP_CATEGORIES = [
        ('aerobics', 'Aerobics'),
        ('zumba', 'Zumba / Dance Fitness'),
        ('hiit', 'HIIT (High-Intensity Interval Training)'),
        ('spin', 'Spin / Indoor Cycling'),
        ('step_aerobics', 'Step Aerobics'),
        ('yoga_hatha', 'Yoga - Hatha'),
        ('yoga_vinyasa', 'Yoga - Vinyasa'),
        ('yoga_power', 'Yoga - Power Yoga'),
        ('pilates', 'Pilates'),
        ('stretch_mobility', 'Stretch & Mobility Classes'),
        ('meditation', 'Meditation / Breathwork'),
        ('body_pump', 'Body Pump / Barbell Classes'),
        ('circuit_training', 'Circuit Training'),
        ('functional_training', 'Functional Training'),
        ('crossfit', 'Cross Training / CrossFit-style Classes'),
        ('boot_camp', 'Boot Camp'),
    ]

    PRICE_TYPE = [
        ('free', 'Free'),
        ('paid', 'Paid'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('full', 'Full'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]

    title = models.CharField(max_length=200, default=0, null=True)
    description = models.CharField(max_length=200, default=0, null=True)
    session_type = models.CharField(max_length=10, choices=SESSION_TYPE, default='group', null=True)
    pt_category = models.CharField(max_length=50, choices=PT_CATEGORIES, blank=True, null=True)
    group_category = models.CharField(max_length=50, choices=GROUP_CATEGORIES, blank=True, null=True)

    date_of_schedule = models.DateField()
    start_time = models.TimeField('Show Start Time')
    end_time = models.TimeField('Show End Time')

    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name='schedules')
    total_sessions = models.IntegerField()

    price_type = models.CharField(max_length=10, choices=PRICE_TYPE, default='free', null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, null=True)

    location = models.CharField(max_length=200, default="Main Gym")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')

    created = models.DateField(default=timezone.now)
    updated = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.title} - {self.date_of_schedule} {self.start_time}"

    @property
    def booked_slots(self):
        return self.bookings.count()

    @property
    def slots_left(self):
        # Import here to avoid circular import
        confirmed_count = Booking.objects.filter(schedule=self, status="confirmed").count()
        return max(self.total_sessions - confirmed_count, 0)

    @property
    def computed_status(self):
        if self.status == 'cancelled':
            return 'cancelled'

        now = timezone.localtime()
        today = now.date()
        current_time = now.time()

        if self.date_of_schedule < today:
            return 'expired'
        if self.date_of_schedule == today and self.end_time <= current_time:
            return 'expired'

        if self.slots_left <= 0:
            return 'full'

        return 'active'

    def refresh_status(self, save=True):
        if self.status == 'cancelled':
            return

        new_status = self.computed_status
        if new_status != self.status:
            self.status = new_status
            if save:
                self.save(update_fields=['status'])


# ==========================================
# DIET
# ==========================================
class Diet(models.Model):
    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='diets')
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name='diets')

    date = models.DateField(default=timezone.now)
    goal = models.TextField(blank=True, null=True)
    breakfast = models.TextField(blank=True, null=True)
    middle_food1 = models.TextField(blank=True, null=True)
    lunch = models.TextField(blank=True, null=True)
    middle_food2 = models.TextField(blank=True, null=True)
    dinner = models.TextField(blank=True, null=True)
    middle_food3 = models.TextField(blank=True, null=True)
    snacks = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Diet for {self.member.username} on {self.date}"


# ==========================================
# PAYMENT METHOD
# ==========================================
class PaymentMethod(models.Model):
    METHOD_TYPE_CHOICES = [
        ('cash', 'Cash (Offline)'),
        ('upi', 'UPI (Online)'),
    ]

    method_type = models.CharField(max_length=20, choices=METHOD_TYPE_CHOICES, unique=True)
    display_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)

    gateway_key = models.CharField(max_length=200, blank=True, null=True)
    gateway_secret = models.CharField(max_length=200, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name

    class Meta:
        verbose_name = "Payment Method"
        verbose_name_plural = "Payment Methods"


# ==========================================
# PAYMENT (UNIFIED MODEL)
# ==========================================
class Payment(models.Model):
    STATUS_CHOICES = [
        ('initiated', 'Payment Initiated'),
        ('processing', 'Processing'),
        ('pending_trainer', 'Pending Trainer Confirmation'),
        ('pending_admin', 'Pending Admin Confirmation'),
        ('success', 'Payment Success'),
        ('failed', 'Payment Failed'),
    ]

    PAYMENT_FOR_CHOICES = [
        ('membership', 'Membership Plan'),
        ('session', 'Session Booking'),
    ]

    payment_id = models.CharField(max_length=100, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments_made')

    # Generic relation to link to Membership OR Booking
    payment_for = models.CharField(max_length=20, choices=PAYMENT_FOR_CHOICES)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.PROTECT)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='initiated')

    # Online payment
    transaction_id = models.CharField(max_length=200, blank=True, null=True)
    gateway_order_id = models.CharField(max_length=200, blank=True, null=True)
    gateway_response = models.JSONField(blank=True, null=True)

    # Cash payment
    cash_receiver_type = models.CharField(
        max_length=20,
        choices=[('trainer', 'Trainer'), ('admin', 'Admin')],
        blank=True,
        null=True
    )
    received_by_trainer = models.ForeignKey(
        Trainer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments_received'
    )
    received_by_admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments_received_admin',
        limit_choices_to={'is_staff': True}
    )

    initiated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    user_notes = models.TextField(blank=True)
    remarks = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-initiated_at']

    def save(self, *args, **kwargs):
        if not self.payment_id:
            self.payment_id = self.generate_payment_id()
        super().save(*args, **kwargs)

    def generate_payment_id(self):
        today = timezone.now().strftime('%Y%m%d')
        random_suffix = str(uuid.uuid4().int)[:6]
        return f"PAY-{today}-{random_suffix}"

    def mark_success(self, transaction_id=None):
        self.status = 'success'
        self.completed_at = timezone.now()
        if transaction_id:
            self.transaction_id = transaction_id
        self.save(update_fields=['status', 'completed_at', 'transaction_id'])
        self._confirm_purchase()

    def mark_failed(self, reason=None):
        self.status = 'failed'
        if reason:
            self.remarks = reason
        self.save(update_fields=['status', 'remarks'])

    def _confirm_purchase(self):
        purchase = self.content_object
        if hasattr(purchase, 'confirm_booking'):
            purchase.confirm_booking()
        elif hasattr(purchase, 'activate_membership'):
            purchase.activate_membership()

    def __str__(self):
        return f"{self.payment_id} - ₹{self.amount} - {self.get_status_display()}"


# ==========================================
# CASH PAYMENT REQUEST
# ==========================================
class CashPaymentRequest(models.Model):
    REQUEST_TYPE_CHOICES = [
        ('user_to_trainer', 'User → Trainer'),
        ('user_to_admin', 'User → Admin'),
        ('trainer_to_admin', 'Trainer → Admin'),
    ]

    STATUS_CHOICES = [
        ('pending_trainer', 'Waiting for Trainer'),
        ('pending_admin', 'Waiting for Admin'),
        ('trainer_confirmed', 'Trainer Confirmed'),
        ('admin_confirmed', 'Admin Confirmed (Complete)'),
        ('rejected', 'Rejected'),
    ]

    request_id = models.CharField(max_length=100, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cash_requests_made')
    trainer = models.ForeignKey(Trainer, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='cash_requests_received')
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cash_requests_admin',
        limit_choices_to={'is_staff': True}
    )

    request_type = models.CharField(max_length=30, choices=REQUEST_TYPE_CHOICES)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='cash_requests')

    created_at = models.DateTimeField(auto_now_add=True)
    trainer_confirmed_at = models.DateTimeField(null=True, blank=True)
    admin_confirmed_at = models.DateTimeField(null=True, blank=True)

    user_notes = models.TextField(blank=True)
    trainer_notes = models.TextField(blank=True)
    admin_notes = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)

    parent_request = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='child_requests')

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.request_id:
            self.request_id = self.generate_request_id()
        super().save(*args, **kwargs)

    def generate_request_id(self):
        today = timezone.now().strftime('%Y%m%d')
        random_suffix = str(uuid.uuid4().int)[:6]
        return f"CASHREQ-{today}-{random_suffix}"

    def trainer_confirm(self, notes=""):
        self.status = 'trainer_confirmed'
        self.trainer_confirmed_at = timezone.now()
        self.trainer_notes = notes
        self.save(update_fields=['status', 'trainer_confirmed_at', 'trainer_notes'])
        self.payment.mark_success()
        self._create_trainer_to_admin_request()

    def admin_confirm(self, notes=""):
        self.status = 'admin_confirmed'
        self.admin_confirmed_at = timezone.now()
        self.admin_notes = notes
        self.save(update_fields=['status', 'admin_confirmed_at', 'admin_notes'])
        if self.request_type == 'user_to_admin':
            self.payment.mark_success()

    def reject(self, reason):
        self.status = 'rejected'
        self.rejection_reason = reason
        self.save(update_fields=['status', 'rejection_reason'])
        self.payment.mark_failed(reason=reason)

    def _create_trainer_to_admin_request(self):
        UserModel = get_user_model()

        admin_user = UserModel.objects.filter(
            is_staff=True,
            is_superuser=True
        ).first()

        if admin_user:
            CashPaymentRequest.objects.create(
                user=self.user,
                trainer=self.trainer,
                admin=admin_user,
                request_type='trainer_to_admin',
                status='pending_admin',
                amount=self.amount,
                payment=self.payment,
                parent_request=self
            )

    def __str__(self):
        return f"{self.request_id} - {self.get_status_display()}"


# ==========================================
# BOOKING (Uses string reference for Payment)
# ==========================================
class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Payment'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='bookings')

    # ⭐ String reference - no import needed
    payment = models.ForeignKey(
        'Payment',  # String reference
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bookings'
    )

    booked_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    class Meta:
        unique_together = ['user', 'schedule']
        ordering = ['-booked_at']

    def save(self, *args, **kwargs):
        if self._state.adding:
            if self.schedule.price_type == 'free' or self.schedule.price == 0:
                self.status = 'confirmed'
            else:
                self.status = 'pending'
        super().save(*args, **kwargs)

    def confirm_booking(self):
        self.status = 'confirmed'
        self.save(update_fields=['status'])

    def __str__(self):
        return f"{self.user.username} - {self.schedule.title} - {self.status}"


# ==========================================
# USER MEMBERSHIP (Uses string reference for Payment)
# ==========================================
class UserMembership(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending Payment"),
        ("active", "Active"),
        ("expired", "Expired"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships')
    plan = models.ForeignKey(MembershipPlan, on_delete=models.CASCADE)

    # ⭐ String reference - no import needed
    payment = models.ForeignKey(
        'Payment',  # String reference
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='memberships'
    )

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    queue_position = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def activate_membership(self):
        from datetime import timedelta

        today = date.today()

        # Get ALL future/active memberships ordered
        memberships = UserMembership.objects.filter(
            user=self.user,
            status="active"
        ).order_by("end_date")

        last_membership = memberships.last()

        if last_membership and last_membership.end_date >= today:
            # QUEUED
            self.start_date = last_membership.end_date + timedelta(days=1)

            # Assign queue position
            queued_count = UserMembership.objects.filter(
                user=self.user,
                start_date__gt=today
            ).count()

            self.queue_position = queued_count + 1

        else:
            # NO ACTIVE → start immediately
            self.start_date = today
            self.queue_position = None  # not queued

        self.end_date = self.start_date + timedelta(days=self.plan.duration_days)
        self.status = "active"

        self.save(update_fields=['start_date', 'end_date', 'status', 'queue_position'])
    @property
    def days_left(self):
        if self.end_date:
            return (self.end_date - date.today()).days
        return 0

    @property
    def days_passed(self):
        if self.end_date:
            diff = (date.today() - self.end_date).days
            return diff if diff > 0 else 0
        return 0

    def update_status(self):
        today = date.today()

        if self.start_date and today < self.start_date:
            self.status = "pending"

        elif self.start_date and self.end_date and self.start_date <= today <= self.end_date:
            self.status = "active"

        elif self.end_date and today > self.end_date:
            self.status = "expired"

            # 🔥 Activate next queued membership
            next_membership = UserMembership.objects.filter(
                user=self.user,
                start_date__gt=self.start_date
            ).order_by("start_date").first()

            if next_membership:
                next_membership.activate_membership()

        self.save(update_fields=["status"])
    def __str__(self):
        return f"{self.user.username} - {self.plan.name} - {self.status}"

    @property
    def is_queued(self):
        return self.start_date and self.start_date > date.today()



# workoutplan---------------------------------------------------------------------------------------------------------------------------------------


from django.db import models


# Exercise Library
class Exercise(models.Model):

    MUSCLE_GROUP = [
        ("chest","Chest"),
        ("back","Back"),
        ("legs","Legs"),
        ("shoulders","Shoulders"),
        ("arms","Arms"),
        ("core","Core"),
        ("triceps", "triceps"),
    ]

    name = models.CharField(max_length=200)
    muscle_group = models.CharField(max_length=50, choices=MUSCLE_GROUP)
    equipment = models.CharField(max_length=100, blank=True)
    video_url = models.URLField(blank=True, null=True)

    video_file = models.FileField(
        upload_to="exercise_videos/",
        blank=True,
        null=True
    )
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


    def get_youtube_embed(self):
        if not self.video_url:
            return ""

        patterns = [
            r"v=([^&]+)",      # normal youtube
            r"youtu\.be/([^?]+)",
            r"shorts/([^?]+)"
        ]

        for pattern in patterns:
            match = re.search(pattern, self.video_url)
            if match:
                return f"https://www.youtube.com/embed/{match.group(1)}"

        return ""


# Workout Plan
class WorkoutPlan(models.Model):

    trainer = models.ForeignKey(Trainer,on_delete=models.CASCADE,related_name="workout_plans")

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    duration_weeks = models.IntegerField(default=4)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# Workout Day (Split)
class WorkoutDay(models.Model):

    plan = models.ForeignKey(
        WorkoutPlan,
        on_delete=models.CASCADE,
        related_name="days"
    )

    day_number = models.IntegerField()

    title = models.CharField(max_length=200)

    class Meta:
        ordering = ["day_number"]

    def __str__(self):
        return f"{self.plan.name} Day {self.day_number}"

# Exercises inside each day
class WorkoutExercise(models.Model):

    workout_day = models.ForeignKey(
        WorkoutDay,
        on_delete=models.CASCADE,
        related_name="exercises"
    )

    exercise = models.ForeignKey(Exercise,on_delete=models.CASCADE)

    sets = models.IntegerField()
    reps = models.IntegerField()
    rest_time = models.IntegerField(help_text="seconds")

    order = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.exercise.name} {self.sets}x{self.reps}"

# Plan assigned to users
class UserWorkout(models.Model):

    client = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="workouts")

    trainer = models.ForeignKey(Trainer,on_delete=models.CASCADE)

    plan = models.ForeignKey(WorkoutPlan,on_delete=models.CASCADE)


    active = models.BooleanField(default=True)

    assigned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client.username} - {self.plan.name}"

    def progress(self):
        total = WorkoutExercise.objects.filter(
            workout_day__plan=self.plan
        ).count()

        completed = WorkoutLog.objects.filter(
            client=self.client,
            exercise__workout_day__plan=self.plan
        ).values("exercise").distinct().count()

        if total == 0:
            return 0

        return int((completed / total) * 100)
# Workout Log (user progress)
class WorkoutLog(models.Model):

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workout_logs"
    )

    exercise = models.ForeignKey(
        WorkoutExercise,
        on_delete=models.CASCADE
    )

    workout_date = models.DateField(default=now)

    completed = models.BooleanField(default=True)

    class Meta:
        ordering = ["-workout_date"]

    def __str__(self):
        return f"{self.client} - {self.exercise.exercise.name}"


class WorkoutSetLog(models.Model):

    workout_log = models.ForeignKey(
        WorkoutLog,
        on_delete=models.CASCADE,
        related_name="sets"
    )

    set_number = models.IntegerField()

    weight_used = models.FloatField()

    reps_done = models.IntegerField()

    def __str__(self):
        return f"{self.workout_log.exercise.exercise.name} - Set {self.set_number}"



