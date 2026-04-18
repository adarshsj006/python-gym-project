from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.views.decorators.http import require_POST

from new_app.decorators import trainer_required
from .form import DietForm, WorkoutPlanForm, WorkoutDayForm, WorkoutExerciseForm, AssignWorkoutForm
from .models import Trainer, Schedule, User, Diet, CashPaymentRequest, MembershipPlan, Login

def trainer_base(request):
    return render(request, "trainer/trainer_base.html")




from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import timedelta



# ==========================================
# HELPER: Get Trainer from User
# ==========================================

def get_trainer_from_user(user):
    """
    Get Trainer instance from logged-in user
    Returns None if user is not a trainer
    """
    try:
        return user.Trainer  # Based on your model: related_name='Trainer'
    except Trainer.DoesNotExist:
        return None


# ==========================================
# TRAINER: CASH PAYMENT REQUESTS
# ==========================================

@login_required
@trainer_required
def trainer_cash_requests(request):
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    pending_requests = CashPaymentRequest.objects.filter(
        trainer=trainer,
        status='pending_trainer'
    ).select_related('user', 'payment').order_by('-created_at')

    confirmed_requests = CashPaymentRequest.objects.filter(
        trainer=trainer,
        status='trainer_confirmed'
    ).select_related('user', 'payment').order_by('-trainer_confirmed_at')

    completed_requests = CashPaymentRequest.objects.filter(
        trainer=trainer,
        status='admin_confirmed'
    ).select_related('user', 'payment').order_by('-admin_confirmed_at')[:10]

    return render(request, 'trainer/trainer_cash_requests.html', {
        'trainer': trainer,
        'pending_requests': pending_requests,
        'confirmed_requests': confirmed_requests,
        'completed_requests': completed_requests
    })

# ==========================================
# TRAINER: VIEW REQUEST DETAIL
# ==========================================
@login_required
@trainer_required
def trainer_request_detail(request, request_id):
    """
    View details of a specific cash payment request
    """
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    cash_request = get_object_or_404(
        CashPaymentRequest,
        id=request_id,
        trainer=trainer
    )

    return render(request, 'trainer/request_detail.html', {
        'trainer': trainer,
        'cash_request': cash_request
    })


# ==========================================
# TRAINER: DASHBOARD
# ==========================================
@login_required
@trainer_required
def trainer_dashboard(request):
    """
    Trainer main dashboard
    Shows summary of pending requests, completed payments, etc.
    """
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    # Get counts
    pending_count = CashPaymentRequest.objects.filter(
        trainer=trainer,
        status='pending_trainer'
    ).count()

    confirmed_count = CashPaymentRequest.objects.filter(
        trainer=trainer,
        status='trainer_confirmed'
    ).count()

    completed_count = CashPaymentRequest.objects.filter(
        trainer=trainer,
        status='admin_confirmed'
    ).count()

    # Recent requests
    recent_requests = CashPaymentRequest.objects.filter(
        trainer=trainer
    ).select_related('user', 'payment').order_by('-created_at')[:5]




    return render(request, 'trainer/dashboard.html', {
        'trainer': trainer,
        'pending_count': pending_count,
        'confirmed_count': confirmed_count,
        'completed_count': completed_count,
        'recent_requests': recent_requests
    })


# ==========================================
# TRAINER: CONFIRM CASH RECEIVED
# ==========================================

@require_POST
@login_required
@trainer_required
def trainer_confirm_cash(request, request_id):
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    # Get the cash request
    cash_request = get_object_or_404(
        CashPaymentRequest,
        id=request_id,
        trainer=trainer,
        status='pending_trainer'
    )

    notes = request.POST.get('notes', '')

    # Call the model method
    cash_request.trainer_confirm(notes=notes)

    messages.success(
        request,
        f'✅ Cash received! ₹{cash_request.amount} from {cash_request.user.username}. Hand over to Admin.'
    )

    return redirect('trainer_cash_requests')

# ==========================================
# TRAINER: REJECT CASH REQUEST
# ==========================================
@login_required
@trainer_required
def trainer_reject_cash(request, request_id):
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    cash_request = get_object_or_404(
        CashPaymentRequest,
        id=request_id,
        trainer=trainer,
        status='pending_trainer'
    )

    reason = request.POST.get('reason', 'No reason provided')

    cash_request.reject(reason=reason)

    messages.warning(request, 'Payment request rejected.')

    return redirect('trainer_cash_requests')

# ==========================================
# TRAINER: MY SCHEDULES (Optional)
# ==========================================
@login_required
@trainer_required
def trainer_my_schedules(request):
    """
    View trainer's own schedules
    """
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    from datetime import date

    schedules = trainer.schedules.filter(
        date_of_schedule__gte=date.today()
    ).order_by('date_of_schedule', 'start_time')

    return render(request, 'trainer/my_schedules.html', {
        'trainer': trainer,
        'schedules': schedules
    })


# ==========================================
# TRAINER: SCHEDULE BOOKINGS
# ==========================================
@login_required
@trainer_required
def trainer_schedule_bookings(request, schedule_id):
    """
    View bookings for a specific schedule
    """
    trainer = get_trainer_from_user(request.user)

    if not trainer:
        messages.error(request, 'You are not registered as a trainer.')
        return redirect('home')

    from .models import Schedule

    schedule = get_object_or_404(Schedule, id=schedule_id, trainer=trainer)
    bookings = schedule.bookings.all().select_related('user', 'payment')

    return render(request, 'trainer/schedule_bookings.html', {
        'trainer': trainer,
        'schedule': schedule,
        'bookings': bookings
    })


@login_required
@trainer_required
def trainer_profile(request):
    """Trainer profile management"""
    try:
        trainer = Trainer.objects.get(user=request.user)
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer profile not found.')
        return redirect('schedule_list')

    if request.method == 'POST':
        # Update profile
        trainer.Name = request.POST.get('name', trainer.Name)
        trainer.Email = request.POST.get('email', trainer.Email)
        trainer.Phone_number = request.POST.get('phone', trainer.Phone_number)
        trainer.specialization = request.POST.get('specialization', trainer.specialization)
        trainer.experience_years = request.POST.get('experience', trainer.experience_years)

        if 'profile_image' in request.FILES:
            trainer.Profile_image = request.FILES['profile_image']

        trainer.save()

        # Update user model
        request.user.first_name = trainer.Name.split()[0]
        request.user.last_name = ' '.join(trainer.Name.split()[1:])
        request.user.email = trainer.Email
        request.user.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('trainer_profile')

    # Statistics
    total_sessions = Schedule.objects.filter(trainer=trainer).count()
    upcoming_sessions = Schedule.objects.filter(
        trainer=trainer,
        date__gte=timezone.now().date(),
        status__in=['active', 'full']
    ).count()

    total_participants = Bookappoinment1.objects.filter(
        schedule__trainer=trainer,
        status__in=[1, 3]
    ).count()

    context = {
        'trainer': trainer,
        'total_sessions': total_sessions,
        'upcoming_sessions': upcoming_sessions,
        'total_participants': total_participants,
    }
    return render(request, 'trainer/profile.html', context)


@login_required
@trainer_required
def trainer_member_list(request):
    """
    Show all gym members so trainer can choose one to add diet.
    """
    # Only trainers should access this; check related_name='Trainer'
    if not hasattr(request.user, 'Trainer'):
        messages.error(request, "You are not authorized to view this page.")
        return redirect('profile')  # or another safe page

    members = User.objects.all().order_by('first_name', 'last_name')
    return render(request, 'trainer/trainer_member_list.html', {'members': members})


# to add diet to user

@login_required
@trainer_required
def trainer_add_diet_for_member(request, member_id):

    trainer_profile = getattr(request.user, 'Trainer', None)
    if trainer_profile is None:
        messages.error(request, "You are not authorized to add diet plans.")
        return redirect('profile')

    member = get_object_or_404(Login, pk=member_id)

    if request.method == 'POST':
        form = DietForm(request.POST)
        if form.is_valid():
            diet = form.save(commit=False)
            diet.trainer = trainer_profile
            diet.member = member
            diet.save()

            return redirect('trainer_member_list')
    else:
        form = DietForm()

    return render(request, 'trainer/trainer_add_diet_for_member.html', {
        'form': form,
        'member': member,
    })
@login_required
@trainer_required
def trainer_my_diets(request):
    """
    Show all diet plans created by the logged-in trainer,
    with the user (member) details.
    """
    # Get the trainer profile for this Login user (related_name='Trainer')
    trainer_profile = getattr(request.user, 'Trainer', None)
    if trainer_profile is None:
        messages.error(request, "You are not authorized to view diet plans.")
        return redirect('profile')  # or another safe page

    # Diets created by this trainer
    diets = (
        Diet.objects
        .filter(trainer=trainer_profile)
        .select_related('member')  # so we can access member (User) fields
        .order_by('-date', '-created_at')
    )

    return render(request, 'trainer/trainer_given_diets.html', {'diets': diets})


# trainer view user subscribed plans
# def trainer_memberships(request):
#     memberships = UserMembership.objects.select_related("user", "plan")
#
#     return render(request, "trainer/memberships.html", {"memberships": memberships})


@login_required
@trainer_required
def all_schedulel_ist (request):
    schedule = MembershipPlan.object.all()

    return render(request,"trainer/all_schedules_list.html",{"schedule":schedule})






from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import WorkoutPlan, WorkoutDay, WorkoutExercise, Trainer
from .form import *



# =====================================
# CREATE WORKOUT PLAN
# =====================================
@login_required
@trainer_required
def create_workout_plan(request):

    trainer = Trainer.objects.get(user=request.user)

    if request.method == "POST":

        form = WorkoutPlanForm(request.POST)

        if form.is_valid():

            plan = form.save(commit=False)
            plan.trainer = trainer
            plan.save()

            return redirect("plan_detail", plan.id)

    else:
        form = WorkoutPlanForm()

    return render(request, "trainer/create_workout_plan.html", {
        "form": form
    })


# =====================================
# LIST TRAINER PLANS
# =====================================
@login_required
@trainer_required
def plan_list(request):

    trainer = Trainer.objects.get(user=request.user)

    plans = WorkoutPlan.objects.filter(trainer=trainer)

    return render(request, "trainer/plan_list.html", {
        "plans": plans
    })


# =====================================
# PLAN DETAIL
# =====================================
@login_required
@trainer_required
def plan_detail(request, plan_id):

    trainer = request.user.Trainer

    plan = get_object_or_404(
        WorkoutPlan,
        id=plan_id,
        trainer=trainer   # 🔥 IMPORTANT
    )

    days = plan.days.all()

    return render(request, "trainer/plan_detail.html", {
        "plan": plan,
        "days": days
    })


# =====================================
# ADD WORKOUT DAY
# =====================================
@login_required
@trainer_required
def add_workout_day(request, plan_id):

    # ✅ FIX: define trainer
    trainer = request.user.Trainer

    # ✅ secure plan (only trainer's own plan)
    plan = get_object_or_404(
        WorkoutPlan,
        id=plan_id,
        trainer=trainer
    )

    last_day = WorkoutDay.objects.filter(plan=plan).order_by("-day_number").first()
    next_day_number = last_day.day_number + 1 if last_day else 1

    if request.method == "POST":
        form = WorkoutDayForm(request.POST)

        if form.is_valid():
            day = form.save(commit=False)
            day.plan = plan
            day.save()

            return redirect("plan_detail", plan.id)

    else:
        form = WorkoutDayForm(initial={"day_number": next_day_number})

    return render(request, "trainer/add_workout_day.html", {
        "form": form,
        "plan": plan,
        "next_day_number": next_day_number
    })
# =====================================
# ADD EXERCISE
# =====================================
@login_required
@trainer_required
def add_exercise(request, day_id):
    trainer = request.user.Trainer

    day = get_object_or_404(
        WorkoutDay,
        id=day_id,
        plan__trainer=trainer
    )

    if request.method == "POST":

        form = WorkoutExerciseForm(request.POST)

        if form.is_valid():

            exercise = form.save(commit=False)
            exercise.workout_day = day
            exercise.save()

            return redirect("plan_detail", day.plan.id)

    else:
        form = WorkoutExerciseForm()

    return render(request, "trainer/add_exercise.html", {
        "form": form,
        "day": day
    })


# =====================================
# ASSIGN WORKOUT
# =====================================
@login_required
@trainer_required
def assign_workout(request):
    trainer = get_object_or_404(Trainer, user=request.user)

    form = AssignWorkoutForm(request.POST or None, trainer=trainer)

    if form.is_valid():
        assignment = form.save(commit=False)
        assignment.trainer = trainer
        assignment.save()

        return redirect("trainer_workout_assignment_list")

    return render(request, "trainer/assign_workout.html", {
        "form": form,
    })



@login_required
@trainer_required
def trainer_workout_assignment_list(request):

    trainer = Trainer.objects.get(user=request.user)

    assignments = UserWorkout.objects.filter(trainer=trainer)

    return render(request,"trainer/trainer_workout_assignment_list.html",{
        "assignments":assignments
    })




@login_required
@trainer_required
def trainer_monitor_workouts(request, client_id):

    client = get_object_or_404(Login, id=client_id)

    # ✅ Get assigned workout
    user_workout = UserWorkout.objects.filter(
        client=client,
        active=True
    ).select_related("plan").first()

    days = []
    completed_exercises = []

    if user_workout:
        days = user_workout.plan.days.prefetch_related("exercises__exercise")

        completed_exercises = list(
            WorkoutLog.objects.filter(
                client=client
            ).values_list("exercise_id", flat=True)
        )

    # ✅ DEBUG (IMPORTANT)
    print("CLIENT:", client)
    print("PLAN:", user_workout)
    print("DAYS:", days)
    print("COMPLETED:", completed_exercises)

    return render(
        request,
        "trainer/monitor_workouts.html",
        {
            "client": client,
            "user_workout": user_workout,
            "days": days,
            "completed_exercises": completed_exercises,
        }
    )
    client = get_object_or_404(Login, id=client_id)

    user_workout = UserWorkout.objects.filter(
        client=client,
        active=True
    ).first()

    days = []
    completed_exercises = []

    if user_workout:
        days = user_workout.plan.days.prefetch_related("exercises__exercise")

        completed_exercises = list(
            WorkoutLog.objects.filter(
                client=client
            ).values_list("exercise_id", flat=True)
        )

    return render(
        request,
        "trainer/monitor_workouts.html",
        {
            "client": client,
            "days": days,
            "completed_exercises": completed_exercises,
        }
    )
@login_required
@trainer_required
def trainer_all_clients_progress(request):

    user_workouts = UserWorkout.objects.select_related(
        "client", "plan"
    ).all()

    return render(request, "trainer/all_clients_progress.html", {
        "user_workouts": user_workouts
    })



User = get_user_model()
@login_required
@trainer_required
def trainer_client_detail(request, client_id):

    client = get_object_or_404(User, id=client_id)   # ✅ ADD THIS

    logs = WorkoutLog.objects.filter(
        client=client
    ).select_related("exercise")

    return render(request, "trainer/trainer_client_detail.html", {
        "logs": logs,
        "client": client   # ✅ PASS THIS
    })


from django.http import JsonResponse
from .models import WorkoutSetLog
@login_required
@trainer_required
def weight_progress_data(request, client_id, exercise_id):

    sets = WorkoutSetLog.objects.filter(
        workout_log__client_id=client_id,
        workout_log__exercise_id=exercise_id
    ).order_by("workout_log__workout_date")

    data = {
        "labels": [str(s.workout_log.workout_date) for s in sets],
        "weights": [s.weight_used for s in sets],
    }

    return JsonResponse(data)



@login_required
@trainer_required
def trainer_workout_assignment_delete(request, assignment_id):

    assignment = get_object_or_404(UserWorkout, id=assignment_id)

    assignment.delete()

    return redirect("trainer_workout_assignment_list")

@login_required
@trainer_required
def trainer_created_workout_list(request):
    trainer = request.user.Trainer

    plans = WorkoutPlan.objects.filter(trainer=trainer)
    return render(request,"trainer/trainer_created_workout_list.html", {"plans": plans})

@login_required
@trainer_required
def delete_workout_plan(request, plan_id):

    plan = get_object_or_404(WorkoutPlan, id=plan_id)

    # optional safety (important)
    if plan.trainer.user != request.user:
        return redirect("trainer_created_workout_list")

    plan.delete()

    return redirect("trainer_created_workout_list")



@login_required
@trainer_required
def edit_workout_plan(request, plan_id):

    plan = get_object_or_404(WorkoutPlan, id=plan_id)

    if request.method == "POST":
        form = WorkoutPlanForm(request.POST, instance=plan)

        if form.is_valid():
            form.save()
            return redirect("trainer_created_workout_list")
    else:
        form = WorkoutPlanForm(instance=plan)

    return render(request, "trainer/edit_workout_plan.html", {
        "form": form
    })


@login_required
@trainer_required
def delete_workout_plan(request, plan_id):
    trainer = Trainer.objects.get(user=request.user)

    plan = get_object_or_404(WorkoutPlan, id=plan_id, trainer=trainer)

    plan.delete()

    return redirect("trainer_created_workout_list")



@login_required
@trainer_required
def delete_workout_exercise(request, ex_id):

    exercise = get_object_or_404(WorkoutExercise, id=ex_id)

    # prevent delete if assigned
    is_used = UserWorkout.objects.filter(
        plan=exercise.workout_day.plan
    ).exists()

    if is_used:
        messages.error(request, "Cannot delete. Plan already assigned.")
        return redirect("plan_detail", exercise.workout_day.plan.id)

    plan_id = exercise.workout_day.plan.id
    exercise.delete()

    return redirect("plan_detail", plan_id)