from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import render, redirect

from new_app.form import UserRegisterForm, LoginRegister, TrainerRegisterForm

# views.py (or accounts/views.py)
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

from new_app.models import User


# from new_app.form import TrainerRegisterForm, LoginRegister, UserRegisterForm


# Create your views here.
def home(request):
    return render(request, "home.html")


# regitration Trainer
def trainer_registration (request):

        if request.method == 'POST':
            form1 = TrainerRegisterForm(request.POST, request.FILES)
            login_form = LoginRegister(request.POST)

            if form1.is_valid() and login_form.is_valid():
                trainer = login_form.save(commit=False)
                trainer.is_manager = True
                trainer.save()

                user1 = form1.save(commit=False)
                user1.user = trainer
                user1.save()


        else:
            form1 = TrainerRegisterForm()
            login_form = LoginRegister()



        return render(request,"trainer_register.html",{"form": form1, "login_form": login_form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('uname')
        password = request.POST.get('pass')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('admin_base')
            elif hasattr(user, 'Trainer'):
                return redirect('trainer_base')
            else:
                return redirect('user_base')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')



@login_required
def logout_view(request):
    """
    Logs out any logged-in user (admin, trainer, normal user)
    and redirects to login page or home page.
    """
    logout(request)
    return redirect('login')  # change 'login' to your login/home URL name

def signup(request):
    return render(request, "signup.html")

def user_registration(request):

        if request.method == 'POST':
            form1 = UserRegisterForm(request.POST, request.FILES)
            login_form = LoginRegister(request.POST)

            if form1.is_valid() and login_form.is_valid():
                trainer = login_form.save(commit=False)
                trainer.is_manager = True
                trainer.save()

                user1 = form1.save(commit=False)
                user1.user = trainer
                user1.save()


        else:
            form1 = UserRegisterForm()
            login_form = LoginRegister()

        return render(request, "user_register.html", {"form": form1, "login_form": login_form})

# logout for all

# profile view for all

def profile_view(request):
    user = request.user   # this is your Login instance

    # Safely try to get attached profiles
    try:
        user_profile = user.User      # from related_name='User'
    except ObjectDoesNotExist:        #inbuild django coore
        user_profile = None

    try:
        trainer_profile = user.Trainer  # from related_name='Trainer'
    except ObjectDoesNotExist:
        trainer_profile = None

    is_admin = user.is_staff or user.is_superuser

    context = {
        'user': user,
        'user_profile': user_profile,
        'trainer_profile': trainer_profile,
        'is_admin': is_admin,
    }
    return render(request, 'profile.html', context)


def edit_profile(request):
    user = request.user

    user_profile = getattr(user, 'User', None)
    trainer_profile = getattr(user, 'Trainer', None)

    if trainer_profile is not None:
        profileform = TrainerRegisterForm
        instance = trainer_profile
    elif user_profile is not None:
        profileform = UserRegisterForm
        instance = user_profile
    else:
        messages.error(request, "No profile found to edit.")
        return redirect('profile')

    # ✅ POST
    if request.method == 'POST':
        form = profileform(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')

    # ✅ GET (and invalid POST)
    else:
        form = profileform(instance=instance)

    return render(request, 'profile_edit.html', {'form': form})