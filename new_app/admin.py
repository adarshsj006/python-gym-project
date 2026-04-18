from django.contrib import admin
from .models import User, Trainer, Login, Schedule, MembershipPlan, UserMembership, Booking, Diet, CashPaymentRequest, \
    Payment, PaymentMethod, Exercise, WorkoutPlan, WorkoutDay, WorkoutExercise, UserWorkout

admin.site.register(User)
admin.site.register(Trainer)
admin.site.register(Login)

# Only Schedule needs special handling for the dynamic form

admin.site.register(Schedule)
admin.site.register(MembershipPlan)
admin.site.register(UserMembership)
admin.site.register(Booking)
admin.site.register(Diet)
admin.site.register(PaymentMethod)
admin.site.register(Payment)
admin.site.register(CashPaymentRequest)



 # WORKOUT PLAN

admin.site.register(Exercise)
admin.site.register(WorkoutPlan)
admin.site.register(WorkoutDay)
admin.site.register(WorkoutExercise)
admin.site.register(UserWorkout)