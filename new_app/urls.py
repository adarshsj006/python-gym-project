
from new_app import views, adminviews, trainerviews, userviews

from django.conf import settings
from django.conf.urls.static import static
from django.urls import path


urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # User URLs-----------------------------------------------------------------------------------------------------------------------------------------------------------------------
    path("user_base", userviews.user_base, name="user_base"),
    path("user_dashboard", userviews.user_dashboard, name="user_dashboard"),
    path("plan_delete/<int:id>/", userviews.plan_delete, name="plan_delete"),
     path('my-memberships/', userviews.my_memberships, name='my_memberships'),
    path('my-bookings/', userviews.my_bookings, name='my_bookings'),
    path('my-payments/', userviews.my_payments, name='my_payments'),

    # MEMBERSHIP
    path('user_membership_plans', userviews.user_membership_plan_list, name='user_membership_plans'),
    path('user_membership_plan_detail/<int:plan_id>/', userviews.user_membership_plan_detail, name='user_membership_plan_detail'),
    path('choose_payment_membership/<int:plan_id>/', userviews.choose_payment_membership,name='choose_payment_membership'),
    path('user_cash_payment_form/<int:plan_id>/', userviews.user_cash_payment_form, name='pay_cash_membership'),
    path('membership/plan/<int:plan_id>/pay-online/', userviews.pay_online_membership, name='pay_online_membership'),

    # SESSION
    path('sessions/', userviews.session_list, name='session_list'),
    path('session/<int:schedule_id>/', userviews.session_detail, name='session_detail'),
    path('session/<int:schedule_id>/choose-payment/', userviews.choose_payment_session, name='choose_payment_session'),
    path('session/<int:schedule_id>/pay-cash/', userviews.pay_cash_session, name='pay_cash_session'),
    path('session/<int:schedule_id>/pay-online/', userviews.pay_online_schedule, name='pay_online_session'),

    path('user_my_diets_view/', userviews.user_my_diets_view, name='user_my_diets_view'),

    #workout plan------------------------------------------------------
path("my-workout/",userviews.my_workout,name="my_workout"),

path("workout-day/<int:day_id>/", userviews.workout_day, name="workout_day"),
path("complete/<int:exercise_id>/<int:day_id>/",
userviews.complete_exercise,
name="complete_exercise"),

path('progress-chart/', userviews.progress_chart, name='progress_chart'),
    path("log_workout/<int:exercise_id>/",userviews.log_workout_sets,name="log_workout_sets"),



    # user end------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

    # Authentication
    path("login", views.login_view, name="login"),
    path("signup", views.signup, name="signup"),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile_edit', views.edit_profile, name='profile_edit'),

    # registration
        path("trainer_register", views.trainer_registration, name="trainer_register"),
        path("user_register", views.user_registration, name="user_register"),



    # admin-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

        path("admin_base", adminviews.admin_base, name="admin_base"),
        path("admin_accept_offline_payment/<int:payment_id>/", adminviews.admin_accept_offline_payment, name="admin_accept_offline_payment"),
        path("admin_reject_payment/<int:payment_id>/",adminviews.admin_reject_payment,name="admin_reject_payment"),
        path('admin_cash_requests/', adminviews.admin_cash_requests, name='cash_requests'),
        path('admin_confirm-cash/<int:request_id>/', adminviews.admin_confirm_cash, name='admin_confirm_cash'),
        path('admin_reject-cash/<int:request_id>/', adminviews.admin_reject_cash, name='admin_reject_cash'),

        path('admin_all_payments/', adminviews.admin_all_payments, name='payment_list'),
        path('admin_delete_payment/<int:payment_id>/', adminviews.admin_delete_payment, name='admin_delete_payment'),

         path('admin_all_memberships/', adminviews.admin_all_memberships, name='membership_list'),
        path('admin_all_bookings/', adminviews.admin_all_bookings, name='booking_list'),

        path("admin_create_plan/", adminviews.admin_create_plan, name="admin_create_plan"),
        path("created_plan_list/", adminviews.admin_plan_list, name="created_plan_list"),
    path('membership/delete/<int:pk>/', adminviews.delete_membership_plan, name='delete_membership_plan'),

    path("admin-dashboard/", adminviews.admin_dashboard, name="admindashboard"),



    path('admin_schedules', adminviews.admin_schedule_list, name='admin_schedule_list'),
    path('admin_schedule_create', adminviews.admin_create_schedule, name='admin_create_schedule'),

    path('admin_view_user', adminviews.admin_view_user, name='admin_view_client'),
    path("user_delete/<int:id>/", adminviews.user_delete, name="user_delete"),

    path('admin_view_trainer/', adminviews.admin_view_trainer, name='admin_view_trainer'),
    path("trainer_delete/<int:id>/", adminviews.trainer_delete, name="trainer_delete"),

# admin schedule management
    path("schedule_delete/<int:id>/", adminviews.admin_schedule_delete, name='admin_schedule_delete'),
    path('schedule_update/<int:id>/', adminviews.admin_schedule_update, name='admin_schedule_update'),
    path("admin_view_all_users_in_schedule<int:id>", adminviews.admin_view_all_users_in_schedule, name="admin_view_all_users_in_schedule"),

# workout plan-
path("exercises/", adminviews.exercise_list, name="exercise_list"),
path("add-exercise/", adminviews.add_exercise, name="add_exercise"),
path("exercise/edit/<int:id>/", adminviews.edit_exercise, name="edit_exercise"),
path("exercise/delete/<int:id>/", adminviews.delete_exercise, name="delete_exercise"),


    # admin end----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------




# Trainer-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    path("trainer_base", trainerviews.trainer_base, name="trainer_base"),
# Trainer: see members
    path('trainer_member_list', trainerviews.trainer_member_list, name='trainer_member_list'),
# Trainer: add diet for a specific member
    path(
        'trainer/<int:member_id>',trainerviews.trainer_add_diet_for_member,name='trainer_add_diet_for_member'),
    # trainer given diets acroding too the users
    path('trainer_diets', trainerviews.trainer_my_diets, name='trainer_given_diets'),
    path('trainer_my-schedules/', trainerviews.trainer_my_schedules, name='my_schedules'),
    path('trainer_reject_cash/<int:request_id>/', trainerviews.trainer_reject_cash, name='trainer_reject_cash'),
    path('trainer_confirm_cash/<int:request_id>/', trainerviews.trainer_confirm_cash, name='trainer_confirm_cash'),
    path('trainer_request_detail<int:request_id>/', trainerviews.trainer_request_detail, name='trainer_request_detail'),
    path('trainer_cash-requests/', trainerviews.trainer_cash_requests, name='trainer_cash_requests'),

    path('trainer_dashboard/', trainerviews.trainer_dashboard, name='dashboard'),
    path('trainer_schedule_bookings<int:schedule_id>/', trainerviews.trainer_schedule_bookings, name='trainer_schedule_bookings'),
    path('trainer_profile/', trainerviews.trainer_profile, name='trainer_profile'),


# workout plan-
    path("trainer/workout-plans/", trainerviews.plan_list, name="plan_list"),

    path("trainer/create-workout-plan/",
         trainerviews.create_workout_plan,
         name="create_workout_plan"),
path(
    "trainer_workout_assignment_delete/<int:assignment_id>/",
    trainerviews.trainer_workout_assignment_delete,
    name="trainer_workout_assignment_delete"
),

path(
    "trainer_created_workout_list/",
    trainerviews.trainer_created_workout_list,
    name="trainer_created_workout_list"
),

    path("trainer/plan/<int:plan_id>/",
         trainerviews.plan_detail,
         name="plan_detail"),

    path("trainer/add-day/<int:plan_id>/",
         trainerviews.add_workout_day,
         name="add_workout_day"),

    path("trainer/add-exercise/<int:day_id>/",
         trainerviews.add_exercise,
         name="add_exercise"),

    path(
        "assign-workout/",
        trainerviews.assign_workout,
        name="assign_workout"
    ),
path("trainer_workout_assignment_list",
         trainerviews.trainer_workout_assignment_list,
         name="trainer_workout_assignment_list"),



path(
"monitor-workouts/<int:client_id>/",
trainerviews.trainer_monitor_workouts,
name="monitor_workouts"
),

path('trainer/exercise/delete/<int:ex_id>/', trainerviews.delete_workout_exercise, name='delete_workout_exercise'),

path('trainer_progress/', trainerviews.trainer_all_clients_progress, name='all_clients_progress'),
path('trainer_client/<int:client_id>/', trainerviews.trainer_client_detail, name='trainer_client_detail'),
path('trainer_plan_delete/<int:plan_id>/', trainerviews.delete_workout_plan, name='delete_workout_plan'),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)