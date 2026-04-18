import random
import string

from django.contrib.contenttypes.models import ContentType

from .decorators import client_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from new_app.models import Schedule, Booking, Diet, MembershipPlan, UserMembership, Payment, Trainer, PaymentMethod, \
    CashPaymentRequest, UserWorkout, WorkoutDay, WorkoutExercise, WorkoutLog, Exercise, WorkoutSetLog





def user_base(request):
    return render(request, "user/user_base.html")



def user_home(request):
    """Homepage for users"""
    # Get featured sessions
    featured_pt = Schedule.objects.filter(
        session_type='pt',
        status='active',
        date__gte=timezone.now().date()
    ).select_related('trainer')[:3]

    featured_group = Schedule.objects.filter(
        session_type='group',
        status='active',
        date__gte=timezone.now().date()
    ).select_related('trainer')[:3]

    context = {
        'featured_pt': featured_pt,
        'featured_group': featured_group,
    }
    return render(request, 'home.html', context)



# login
def user_login(request):
    """User login"""
    if request.user.is_authenticated:
        return redirect('schedule_list')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')

                # Redirect to next page or homepage
                next_url = request.GET.get('next', 'schedule_list')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password')
    else:
        form = UserLoginForm()

    return render(request, 'user/login.html', {'form': form})

@client_required
def user_logout(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('schedule_list')

# to see trainer given diet

def user_my_diets_view(request):
    diets = (
        Diet.objects
        .filter(member=request.user)
        .select_related('trainer')
        .order_by('-date', '-created_at')
    )

    return render(request, 'user/user_my_diets_view.html', {
        'diets': diets,
        'no_profile': False,
    })




# ==========================================
# VIEW 1: LIST ALL MEMBERSHIP PLANS
# Purpose: Show all available membership plans
# URL: /membership/plans/
# Template: payments/membership_plan_list.html.html
# ==========================================
# user_membership_plans
@login_required
@client_required
def user_membership_plan_list(request):
    """
    Display all available membership plans
    User can browse and select a plan
    """
    plans = MembershipPlan.objects.all().order_by('price')

    # Check if user already has active membership
    active_membership = UserMembership.objects.filter(
        user=request.user,
        status='active'
    ).exists()

    context = {
        'plans': plans,
        'active_membership': active_membership,
    }
    return render(request, 'user/user_membership_plans.html', context)


# ==========================================
# VIEW 2: MEMBERSHIP PLAN DETAIL
# Purpose: Show detailed view of selected plan with PAY button
# URL: /membership/plan/<plan_id>/
# Template: membership_plan_detail.html
# need to add this innhtml seperetly?
# ==========================================
@login_required
@client_required
def user_membership_plan_detail(request, plan_id):
    plan = get_object_or_404(MembershipPlan, id=plan_id)

    # 🔥 Current active membership (any plan)
    active_membership = UserMembership.objects.filter(
        user=request.user,
        status='active'
    ).first()

    # 🔥 Any pending membership
    pending_membership = UserMembership.objects.filter(
        user=request.user,
        status='pending'
    ).first()

    # 🔍 Check if same plan already active
    existing_membership = None
    if active_membership and active_membership.plan == plan:
        existing_membership = active_membership

    context = {
        'plan': plan,
        'existing_membership': existing_membership,
        'active_membership': active_membership,
        'pending_membership': pending_membership,
    }

    return render(request, 'user/user_membership_plan_detail.html', context)

# ==========================================
# USER VIEW 3: Choose Payment Method (Membership)
# USE: After clicking PAY, user selects Cash or Online
# PAGE: Two buttons - Pay Cash | Pay Online
# ==========================================
@login_required
@client_required
def choose_payment_membership(request, plan_id):
    """
        Choose payment method for membership
         Uses SHARED template with payment_type='membership'
        """
    plan = get_object_or_404(MembershipPlan, id=plan_id)
    trainers = Trainer.objects.all()

    return render(request, 'user/user_choose_payment.html', {
        'item': plan,
        'trainers': trainers,
        'payment_type': 'membership'
    })


# USER VIEW 4: Pay Cash for Membership
# USE: User submits cash payment request
# FLOW:
#   1. User fills form (select trainer/admin + notes)
#   2. System creates membership (pending)
#   3. System creates payment record
#   4. System creates cash request
#   5. Trainer/Admin gets notification
# ==========================================
@login_required
@client_required
def user_cash_payment_form(request, plan_id):

    plan = get_object_or_404(MembershipPlan, id=plan_id)

    if request.method == 'POST':
        recipient = request.POST.get('recipient')
        trainer_id = request.POST.get('trainer_id')
        notes = request.POST.get('notes', '')

        # ✅ CHECK ACTIVE MEMBERSHIP
        active_membership = UserMembership.objects.filter(
            user=request.user,
            status="active",
            start_date__lte=date.today(),
            end_date__gte=date.today()
        ).exists()

        # Create membership (pending = queued)
        membership = UserMembership.objects.create(
            user=request.user,
            plan=plan,
            status='pending'
        )

        # Create payment
        cash_method = PaymentMethod.objects.get(method_type='cash')
        payment = Payment.objects.create(
            user=request.user,
            payment_for='membership',
            content_type=ContentType.objects.get_for_model(UserMembership),
            object_id=membership.id,
            amount=plan.price,
            payment_method=cash_method,
            user_notes=notes
        )

        membership.payment = payment
        membership.save()

        # Create cash request
        if recipient == 'trainer':
            trainer = Trainer.objects.get(id=trainer_id)
            CashPaymentRequest.objects.create(
                user=request.user,
                trainer=trainer,
                request_type='user_to_trainer',
                status='pending_trainer',
                amount=plan.price,
                payment=payment,
                user_notes=notes
            )
        else:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            admin = User.objects.filter(is_staff=True).first()

            CashPaymentRequest.objects.create(
                user=request.user,
                admin=admin,
                request_type='user_to_admin',
                status='pending_admin',
                amount=plan.price,
                payment=payment,
                user_notes=notes
            )

        # ✅ SMART MESSAGE (QUEUE OR NORMAL)
        if active_membership:
            messages.info(
                request,
                "Membership request sent. This plan will be queued and start after your current membership ends."
            )
        else:
            messages.success(
                request,
                "Membership request sent successfully!"
            )

        return redirect('my_memberships')

    trainers = Trainer.objects.all()
    return render(request, 'user/user_cash_payment_form.html', {
        'item': plan,
        'trainers': trainers,
        'payment_type': 'membership'
    })

# ==========================================
# USER VIEW 5: Pay Online (Demo) for Membership
# USE: User completes simulated online payment
# FLOW:
#   1. User clicks "Complete Payment" button
#   2. System creates membership (active immediately)
#   3. System sets start/end dates
#   4. System creates payment record (success)
#   5. User sees success message
# ==========================================
@login_required
@client_required
def pay_online_membership(request, plan_id):
    """
    Process demo online payment for membership
    Uses SHARED template
    """
    plan = get_object_or_404(MembershipPlan, id=plan_id)

    if request.method == 'POST':
        from datetime import date, timedelta

        # Create active membership
        membership = UserMembership.objects.create(
            user=request.user,
            plan=plan,
            status='pending'  # ⚠️ important
        )

        # Create successful payment
        upi_method, created = PaymentMethod.objects.get_or_create(
            method_type='upi',
        )
        fake_transaction = 'DEMO' + ''.join(random.choices(string.digits, k=10))

        payment = Payment.objects.create(
            user=request.user,
            payment_for='membership',
            content_type=ContentType.objects.get_for_model(UserMembership),
            object_id=membership.id,
            amount=plan.price,
            payment_method=upi_method,
            status='success',
            transaction_id=fake_transaction
        )

        membership.payment = payment
        membership.save()

        # ✅ activate with queue logic
        membership.activate_membership()

        if membership.start_date > date.today():
            messages.info(request, "Membership purchased! It is queued and will start after your current plan.")
        else:
            messages.success(request, "Membership activated successfully!")
        return redirect('my_memberships')

    # GET request - show demo payment page
    return render(request, 'user/user_demo_online_payment.html', {
        'item': plan,  # ⭐ Generic name
        'payment_type': 'membership'  # ⭐ Template identifier
    })

# SESSION VIEWS
# ==========================================

# ==========================================
# USER VIEW 6: Browse Training Sessions
# USE: User sees all upcoming training sessions
# PAGE: Shows session cards with title, date, time, price
# ==========================================
# ==========================================

@login_required
@client_required
def session_list(request):
    """
    Display all available training sessions
    """
    from datetime import date
    schedules = Schedule.objects.filter(
        date_of_schedule__gte=date.today(),
        status='active'
    ).select_related('trainer').order_by('date_of_schedule', 'start_time')

    return render(request, 'user/session_list.html', {
        'schedules': schedules
    })


# ==========================================
# USER VIEW 7: View Session Details
# USE: User clicks session to see full details
# PAGE: Shows trainer, time, slots, BOOK NOW button
# ==========================================
@login_required
@client_required
def session_detail(request, schedule_id):
    """Show session details with BOOK button"""

    schedule = get_object_or_404(Schedule, id=schedule_id)
    existing_booking = Booking.objects.filter(user=request.user, schedule=schedule).first()

    return render(request, 'user/session_detail.html', {
        'schedule': schedule,
        'existing_booking': existing_booking,
        'slots_available': schedule.slots_left > 0
    })


# ==========================================
# USER VIEW 8: Choose Payment Method (Session)
# USE: After clicking BOOK, user selects payment method
# SPECIAL: If free session, auto-books immediately
# ==========================================
@login_required
@client_required
def choose_payment_session(request, schedule_id):

    schedule = get_object_or_404(Schedule, id=schedule_id)

    booking = Booking.objects.filter(user=request.user, schedule=schedule).first()

    if booking and booking.status == "confirmed":
        messages.error(request, "You already booked this session")
        return redirect("my_bookings")

    if schedule.slots_left <= 0:
        messages.error(request, "No slots available")
        return redirect("session_detail", schedule_id=schedule_id)

    # Free session
    if schedule.price_type == "free":
        Booking.objects.create(
            user=request.user,
            schedule=schedule,
            status="confirmed"
        )

        messages.success(request, "✅ Session booked successfully!")
        return redirect("my_bookings")

    # Paid session
    return render(request, "user/user_choose_payment.html", {
        "item": schedule,
        "trainers": [schedule.trainer],
        "payment_type": "session"
    })

# ==========================================
# USER VIEW 9: Pay Cash for Session
# USE: User submits cash payment for session booking
# FLOW: Same as membership cash payment
# ==========================================
@login_required
@client_required
def pay_cash_session(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)

    # ⭐ CHECK IF ALREADY BOOKED
    existing_booking = Booking.objects.filter(
        user=request.user,
        schedule=schedule
    ).first()

    if existing_booking:
        if existing_booking.status == 'confirmed':
            messages.error(request, 'You have already booked this session!')
        else:
            messages.warning(request, 'You already have a pending booking for this session.')
        return redirect('my_bookings')

    # ⭐ CHECK SLOTS AVAILABLE
    if schedule.slots_left <= 0:
        messages.error(request, 'No slots available for this session.')
        return redirect('session_detail', schedule_id=schedule_id)

    if request.method == 'POST':
        recipient = request.POST.get('recipient')
        notes = request.POST.get('notes', '')

        # Create booking (pending)
        booking = Booking.objects.create(
            user=request.user,
            schedule=schedule,
            status='pending'
        )

        # Get payment method
        cash_method, created = PaymentMethod.objects.get_or_create(
            method_type='cash',
            defaults={'display_name': 'Cash Payment', 'is_active': True}
        )

        # Create payment
        payment = Payment.objects.create(
            user=request.user,
            payment_for='session',
            content_type=ContentType.objects.get_for_model(Booking),
            object_id=booking.id,
            amount=schedule.price,
            payment_method=cash_method,
            user_notes=notes
        )

        booking.payment = payment
        booking.save()

        # Create cash request
        if recipient == 'trainer':
            trainer = schedule.trainer
            CashPaymentRequest.objects.create(
                user=request.user,
                trainer=trainer,
                request_type='user_to_trainer',
                status='pending_trainer',
                amount=schedule.price,
                payment=payment,
                user_notes=notes
            )
            messages.success(request, f'💵 Cash payment request sent to {trainer.Name}')
        else:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            admin = User.objects.filter(is_staff=True).first()
            CashPaymentRequest.objects.create(
                user=request.user,
                admin=admin,
                request_type='user_to_admin',
                status='pending_admin',
                amount=schedule.price,
                payment=payment,
                user_notes=notes
            )
            messages.success(request, '💵 Cash payment request sent to Admin')

        return redirect('my_bookings')

    # GET request
    return render(request, 'user/user_cash_payment_form.html', {
        'item': schedule,
        'trainers': [schedule.trainer],
        'payment_type': 'session'
    })

# ==========================================
# USER VIEW 10: Pay Online (Demo) for Session
# USE: User completes simulated online payment for session
# FLOW: Same as membership online payment
# ==========================================
@login_required
@client_required
def pay_online_schedule(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)

    if request.method == 'POST':
        # Create confirmed booking
        booking = Booking.objects.create(
            user=request.user,
            schedule=schedule,
            status='confirmed'
        )

        # Create successful payment
        upi_method = PaymentMethod.objects.get(method_type='upi')
        fake_transaction = 'DEMO' + ''.join(random.choices(string.digits, k=10))

        payment = Payment.objects.create(
            user=request.user,
            payment_for='session',
            content_type=ContentType.objects.get_for_model(Booking),
            object_id=booking.id,
            amount=schedule.price,
            payment_method=upi_method,
            status='success',
            transaction_id=fake_transaction
        )

        booking.payment = payment
        booking.save()

        messages.success(request, 'Payment successful! Session booked.')
        return redirect('my_bookings')

    # GET request
    return render(request, 'user/user_demo_online_payment.html', {
        'item': schedule,
        'payment_type': 'session'
    })


# ==========================================
# USER VIEW 11: My Memberships
# USE: User sees all their memberships (active/pending/expired)
# PAGE: List of memberships with status, dates
# ==========================================
from datetime import date
@login_required
@client_required
def my_memberships(request):
    memberships = UserMembership.objects.filter(
        user=request.user
    ).select_related('plan', 'payment').order_by('start_date')

    today = date.today()

    active_count = 0
    pending_count = 0

    for m in memberships:
        if m.start_date and m.start_date <= today and m.end_date and m.end_date >= today:
            active_count += 1
        elif m.status == "pending":
            pending_count += 1

    return render(request, 'user/my_memberships.html', {
        'memberships': memberships,
        'today': today,
        'active_count': active_count,
        'pending_count': pending_count
    })


# ==========================================
# USER VIEW 12: My Bookings
# USE: User sees all their session bookings
# PAGE: List of bookings with status, session details
# ==========================================
@login_required
@client_required
def my_bookings(request):
    """Show user's all session bookings"""
    bookings = Booking.objects.filter(
        user=request.user
    ).select_related('schedule', 'schedule__trainer', 'payment').order_by('-booked_at')

    return render(request, 'user/my_bookings.html', {
        'bookings': bookings
    })


# ==========================================
# USER VIEW 13: My Payment History
# USE: User sees all their payment transactions
# PAGE: List of all payments with status, amount
# ==========================================
@login_required
@client_required
def my_payments(request):
    payments = Payment.objects.filter(
        user=request.user
    ).select_related('payment_method').order_by('-initiated_at')

    return render(request, 'user/my_payments.html', {
        'payments': payments
    })


# 👉 User dashboard — shows membership info

from django.shortcuts import render, get_object_or_404, redirect
from datetime import date


# 👉 User dashboard — shows membership info
@login_required
@client_required
def user_dashboard(request):

    memberships = UserMembership.objects.filter(user=request.user).select_related("plan")

    # update status + warning flag
    for m in memberships:
        m.update_status()

        m.days_left_value = m.days_left()

        if m.days_left_value is not None:
            m.show_warning = m.days_left_value <= m.plan.warning_days and m.days_left_value >= 0
        else:
            m.show_warning = False

    return render(request, "user/user_dashboard.html", {"memberships": memberships})


# temprary
def plan_delete(request,id):
    data= UserMembership.objects.get(id=id)

    data.delete()
    return redirect('user_view_membership_subscribed')




@login_required
@client_required
def user_payment_history(request):
    payments = Payment.objects.filter(user=request.user)\
        .select_related("membership", "booking")\
        .order_by("-created_at")

    return render(request, "user/payment_history.html", {
        "payments": payments
    })



# workout plan--------------------------------------------------------------------------------------------------------
@login_required
@client_required
def my_workout(request):

    workout = UserWorkout.objects.filter(client=request.user).first()

    return render(request,"user/my_workout.html",{
        "workout":workout
    })

@login_required
@client_required
def workout_day(request, day_id):

    day = get_object_or_404(WorkoutDay, id=day_id)

    exercises = day.exercises.select_related("exercise")

    completed_exercises = WorkoutLog.objects.filter(
        client=request.user,
        completed=True
    ).values_list("exercise_id", flat=True)

    return render(request, "user/workout_day.html", {
        "day": day,
        "exercises": exercises,
        "completed_exercises": completed_exercises
    })

@login_required
@client_required
def complete_exercise(request, ex_id):
        ex = get_object_or_404(WorkoutExercise, id=ex_id)

        WorkoutLog.objects.update_or_create(
            client=request.user,
            exercise=ex.exercise,
            defaults={
                "sets_completed": ex.sets,
                "reps_completed": ex.reps,
                "weight_used": 0,
                "completed": True
            }
        )

        return redirect("workout_day", day_id=day_id)




@login_required
@client_required
def log_workout_sets(request, exercise_id):

    workout_exercise = get_object_or_404(WorkoutExercise, id=exercise_id)

    sets = range(1, workout_exercise.sets + 1)

    if request.method == "POST":

        workout_log = WorkoutLog.objects.create(
            client=request.user,
            exercise=workout_exercise,
            completed=True
        )

        for i in sets:
            weight = request.POST.get(f"weight_{i}")
            reps = request.POST.get(f"reps_{i}")

            WorkoutSetLog.objects.create(
                workout_log=workout_log,
                set_number=i,
                weight_used=weight,
                reps_done=reps
            )

        return redirect("workout_day", day_id=workout_exercise.workout_day.id)

    return render(
        request,
        "user/log_workout_sets.html",
        {
            "exercise": workout_exercise,
            "sets": sets
        }
    )




from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import WorkoutSetLog

@login_required
@client_required
def progress_chart(request):

    logs = WorkoutSetLog.objects.filter(
        workout_log__client=request.user
    ).select_related(
        "workout_log__exercise__exercise"
    ).order_by("workout_log__workout_date")

    labels = []
    weights = []

    for log in logs:
        labels.append(log.workout_log.workout_date.strftime("%d-%m"))
        weights.append(log.weight_used)

    context = {
        "labels": labels,
        "weights": weights
    }

    return render(request, "user/progress_chart.html", context)