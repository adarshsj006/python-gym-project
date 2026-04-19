from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from new_app.form import ScheduleForm, EditScheduleForm, ExerciseForm
from new_app.models import Trainer, User, Schedule, MembershipPlan, Booking, Payment, CashPaymentRequest, WorkoutPlan, \
    Exercise, UserWorkout
from .decorators import admin_required


@admin_required
def admin_base(request):
    if not request.user.is_superuser:
        return redirect('login')
    return render(request, 'admin/admin_base.html')

#  Admin dashboard — shows overall gym statistics
@admin_required
def admin_dashboard(request):
    plans = MembershipPlan.objects.count()
    trainers = Trainer.objects.count()
    users_memberships = UserMembership.objects.count()

    context = {
        "plans": plans,
        "trainers": trainers,
        "memberships": users_memberships
    }
    return render(request, "admin/admindashboard.html", context)

# 👉 Admin create membership plan — allows admin to add new plans from custom UI
@admin_required
def admin_create_plan(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")  # ⭐ ADD
        price = request.POST.get("price")
        duration_days = request.POST.get("duration_days")
        warning_days = request.POST.get("warning_days")

        MembershipPlan.objects.create(
            name=name,
            description=description,  # ⭐ ADD
            price=price,
            duration_days=duration_days,
            warning_days=warning_days
        )

        return redirect("created_plan_list")

    return render(request, "admin/admin_create_plan.html")


#  Admin view membership plans — list all plans created
@admin_required
def admin_plan_list(request):
    plans = MembershipPlan.objects.all()
    return render(request, "admin/created_plan_list.html", {"plans": plans})


#👉 Admin view memberships — monitor user subscriptions

@admin_required
def admin_view_user(request):
    data = User.objects.all()

    return render(request, 'admin/admin_view_client.html',{'data': data})


@admin_required
def user_delete(request,id):
    data= User.objects.get(id=id)

    data.delete()
    return redirect('admin_view_client')


@admin_required
def admin_view_trainer(request):
    data = Trainer.objects.all()

    return render(request, 'admin/admin_view_trainer.html',{'data': data})

@admin_required
def trainer_delete(request,id):
    data= User.objects.get(id=id)

    data.delete()
    return redirect('admin_view_trainer')




from django.shortcuts import render, redirect, get_object_or_404



@admin_required
def admin_schedule_list(request):
        schedules = Schedule.objects.select_related('trainer').all().order_by(
            '-date_of_schedule', 'start_time'
        )

        # Refresh status (active/full/expired) for each schedule
        for s in schedules:
            s.refresh_status(save=True)

        context = {
            'schedules': schedules,}
        return render(request, 'admin/admin_schedule_list.html', context)


@admin_required
def admin_create_schedule(request):
        if request.method == 'POST':
            form = ScheduleForm(request.POST)
            if form.is_valid():
                schedule = form.save()
                schedule.refresh_status(save=True)
                messages.success(request, "Schedule created successfully.")
                return redirect('admin_schedule_list')
        else:
            form = ScheduleForm()

        return render(request, 'admin/admin_create_schedule.html', {'form': form})
@admin_required
def admin_edit_schedule(request, pk):
    """Edit existing schedule"""
    schedule = get_object_or_404(Schedule, pk=pk)

    if request.method == 'POST':
        form = EditScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            updated_schedule = form.save(commit=False)

            # Auto-set for PT
            if updated_schedule.session_type == 'pt':
                updated_schedule.total_sessions = 1

            updated_schedule.save()
            messages.success(request, 'Schedule updated successfully!')
            return redirect('admin_schedule_list')
    else:
        form = EditScheduleForm(instance=schedule)

    context = {
        'form': form,
        'schedule': schedule,
        'title': 'Edit Schedule'
    }
    return render(request, 'admin/edit_schedule.html', context)

@admin_required
def admin_schedule_delete(request, id):
    schedule = get_object_or_404(Schedule, id=id)

    if request.method == 'POST':
        schedule.delete()
        messages.success(request, "Schedule deleted successfully.")
        return redirect('admin_schedule_list')

    # GET -> show confirmation page
    return render(request, 'admin/schedule_confirm_delete.html', {'schedule': schedule})










# edit scheedulue
@admin_required
def admin_schedule_update(request, id):
    schedule = get_object_or_404(Schedule, id=id)

    if request.method == 'POST':
        form = ScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            schedule = form.save()
            # update_schedule_status(schedule, save=True)
            messages.success(request, "Schedule updated successfully.")
            return redirect('admin_schedule_list')
    else:
        form = ScheduleForm(instance=schedule)

    return render(request, 'admin/admin_schedule_update.html', {
        'form': form,
        'schedule': schedule,
    })




from .models import UserMembership


# ==========================================
# ADMIN: ALL MEMBERSHIPS
# ==========================================
@admin_required
def admin_all_memberships(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied')
        return redirect('home')

    memberships = UserMembership.objects.all().select_related(
        'user', 'plan', 'payment'
    ).order_by('-created_at')

    return render(request, 'admin/membership_list.html', {
        'memberships': memberships
    })



def delete_membership_plan(request, pk):
    plan.delete()
    messages.success(request, "Membership plan deleted successfully.")
    return redirect('admin_membership_list')


# ==========================================
# ADMIN: ALL PAYMENTS
# ==========================================
@admin_required
def admin_all_payments(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied')
        return redirect('home')

    # ⭐ CORRECT select_related (only valid ForeignKey fields)
    payments = Payment.objects.all().select_related(
        'user',
        'payment_method',
        'received_by_trainer',
        'received_by_admin'
    ).order_by('-initiated_at')

    return render(request, "admin/payment_list.html", {
        'payments': payments
    })


# ==========================================
# ADMIN: ALL BOOKINGS
# ==========================================
@admin_required
def admin_all_bookings(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied')
        return redirect('home')

    bookings = Booking.objects.all().select_related(
        'user', 'schedule', 'schedule__trainer', 'payment'
    ).order_by('-booked_at')

    return render(request, 'admin/booking_list.html', {
        'bookings': bookings
    })


# =====================================
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from datetime import date, timedelta

from new_app.models import Payment

@admin_required
def admin_accept_offline_payment(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    # Only pending offline payments
    if payment.payment_mode != "offline" or payment.status != "pending":
        messages.info(request, "This payment cannot be approved.")
        return redirect("payment_list")

    # ✅ Mark payment success
    payment.status = "success"
    payment.transaction_id = f"ADMIN-{timezone.now().strftime('%Y%m%d%H%M%S')}"
    payment.save()

    # ⭐ CASE 1 — MEMBERSHIP
    if payment.membership:
        membership = payment.membership

        today = date.today()
        membership.start_date = today
        membership.end_date = today + timedelta(days=membership.plan.duration_days)
        membership.status = "active"
        membership.save()

    # ⭐ CASE 2 — BOOKING
    if payment.booking:
        booking = payment.booking
        booking.payment_status = "paid"
        booking.status = "confirmed"
        booking.save()

    messages.success(request, "Offline payment approved ✅")
    return redirect("payment_list")


# admin reject offline payemnet request
def admin_reject_payment(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    if payment.status != "pending":
        messages.info(request, "Already processed")
        return redirect("payment_list")

    payment.status = "failed"
    payment.save()

    if payment.booking:
        booking = payment.booking
        booking.status = "cancelled"
        booking.payment_status = "failed"
        booking.save()

        booking.schedule.refresh_status(save=True)

    messages.warning(request, "Payment rejected — slot released")
    return redirect("payment_list")


# ==========================================
# ADMIN: CASH REQUESTS DASHBOARD
# ==========================================
@admin_required
def admin_cash_requests(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin only.')
        return redirect('home')

    # Direct user → admin payments
    direct_requests = CashPaymentRequest.objects.filter(
        request_type='user_to_admin',
        status='pending_admin'
    ).select_related('user', 'payment').order_by('-created_at')

    # Trainer → admin handovers
    handover_requests = CashPaymentRequest.objects.filter(
        request_type='trainer_to_admin',
        status='pending_admin'
    ).select_related('user', 'trainer', 'payment').order_by('-created_at')

    # Completed transactions (last 20)
    completed_requests = CashPaymentRequest.objects.filter(
        status='admin_confirmed'
    ).select_related('user', 'payment').order_by('-admin_confirmed_at')[:20]

    return render(request, 'admin/cash_requests.html', {
        'direct_requests': direct_requests,
        'handover_requests': handover_requests,
        'completed_requests': completed_requests
    })


# ==========================================
# ADMIN: CONFIRM CASH RECEIVED
# ==========================================
@admin_required
@require_POST
def admin_confirm_cash(request, request_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')

    cash_request = get_object_or_404(
        CashPaymentRequest,
        id=request_id,
        status='pending_admin'
    )

    notes = request.POST.get('notes', '')
    cash_request.admin_confirm(notes=notes)

    if cash_request.request_type == 'user_to_admin':
        message = f'✅ Cash payment confirmed: ₹{cash_request.amount} from {cash_request.user.username}'
    else:
        message = f'✅ Cash handover confirmed: ₹{cash_request.amount} from {cash_request.trainer.Name}'

    messages.success(request, message)
    return redirect('cash_requests')


# ==========================================
# ADMIN: REJECT CASH REQUEST
# ==========================================
@admin_required
@require_POST
def admin_reject_cash(request, request_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')

    cash_request = get_object_or_404(
        CashPaymentRequest,
        id=request_id,
        status='pending_admin'
    )

    reason = request.POST.get('reason', 'No reason provided')
    cash_request.reject(reason=reason)

    messages.warning(request, 'Cash payment request rejected.')
    return redirect('cash_requests')



def admin_delete_payment(request, payment_id):

    payment = get_object_or_404(Payment, id=payment_id)

    if request.method == "POST":
        payment_id_display = payment.payment_id
        payment.delete()
        messages.success(request, f"Payment {payment_id_display} deleted successfully.")

    return redirect('payment_list')




@admin_required
def admin_view_all_users_in_schedule(request, id):
    schedule = get_object_or_404(Schedule, id=id)

    bookings = Booking.objects.filter(
        schedule=schedule,
        status="confirmed",
        payment__status="success"
    ).select_related("user", "payment")

    return render(request, "admin/admin_view_all_users_in_schedule.html", {
        "schedule": schedule,
        "bookings": bookings
    })




# workout plan-------------------------------------------------------------------------------------------------------



@admin_required
def exercise_list(request):

    exercises = Exercise.objects.all()

    return render(request,"admin/exercise_list.html",{
        "exercises":exercises
    })

@admin_required
def add_exercise(request):

    form = ExerciseForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect("exercise_list")

    return render(request,"admin/add_exercise.html",{
        "form":form
    })

@admin_required
def edit_exercise(request, id):

    exercise = get_object_or_404(Exercise, id=id)

    if request.method == "POST":
        form = ExerciseForm(request.POST, request.FILES, instance=exercise)

        if form.is_valid():
            form.save()
            return redirect("exercise_list")

    else:
        form = ExerciseForm(instance=exercise)

    return render(request, "admin/edit_exercise.html", {"form": form})

@admin_required
def delete_exercise(request, id):

    exercise = get_object_or_404(Exercise, id=id)

    exercise.delete()

    return redirect("exercise_list")

@admin_required
def delete_plan(request, id):
    membership = get_object_or_404(UserMembership, id=id)

    membership.delete()

    return redirect("created_plan_list")
