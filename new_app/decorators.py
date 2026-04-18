from django.shortcuts import redirect
from django.contrib import messages

def client_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_client:
            messages.error(request, "You are not authorized to access this page.")
            return redirect('login')

        return view_func(request, *args, **kwargs)
    return wrapper


from django.shortcuts import redirect
from django.contrib import messages

def trainer_required(view_func):
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('login')

        # ✅ REAL CHECK — based on your models
        if not hasattr(request.user, 'Trainer'):
            messages.error(request, "You are not authorized to access trainer pages.")
            return redirect('home')  # or profile

        return view_func(request, *args, **kwargs)

    return wrapper


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_staff:
            messages.error(request, "You are not authorized to access this page.")
            return redirect('login')

        return view_func(request, *args, **kwargs)
    return wrapper