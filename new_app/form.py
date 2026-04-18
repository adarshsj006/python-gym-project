from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.forms import DateInput, TimeInput
#
from new_app.models import Trainer, Login, User, Diet, WorkoutPlan, Exercise, WorkoutDay, WorkoutExercise, UserWorkout, \
    WorkoutLog


#
#
class LoginRegister(UserCreationForm):
    username = forms.CharField()
    password1 = forms.CharField(label="password",widget=forms.PasswordInput)
    password2 = forms.CharField(label="conform password", widget=forms.PasswordInput)
    class Meta:
        model = Login
        fields = ('username','password1','password2',)

#
#
#
#
class TrainerRegisterForm(forms.ModelForm):
    class Meta:
        model= Trainer
        exclude = ['user']
#
#
class UserRegisterForm(forms.ModelForm):
            class Meta:
                model = User
                exclude = ['user']

from django import forms
from .models import Schedule


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = [
            'title',
            'description',
            'session_type',
            'pt_category',
            'group_category',
            'date_of_schedule',
            'start_time',
            'end_time',
            'trainer',
            'total_sessions',
            'price_type',
            'price',
            'location',
        ]
        widgets = {
            # Calendar widget
            'date_of_schedule': forms.DateInput(
                attrs={
                    'type': 'date',   # HTML5 date input -> calendar
                    'class': 'form-control',
                }
            ),
            # Clock/time widgets
            'start_time': forms.TimeInput(
                attrs={
                    'type': 'time',   # HTML5 time input -> time picker
                    'class': 'form-control',
                }
            ),
            'end_time': forms.TimeInput(
                attrs={
                    'type': 'time',
                    'class': 'form-control',
                }
            ),
        }

    def clean(self):
        cleaned = super().clean()

        start_time = cleaned.get('start_time')
        end_time = cleaned.get('end_time')
        date_of_schedule = cleaned.get('date_of_schedule')
        trainer = cleaned.get('trainer')

        # 1) Time validation
        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError("End time must be after start time.")

        # 2) Session type / category validation
        session_type = cleaned.get('session_type')
        pt_category = cleaned.get('pt_category')
        group_category = cleaned.get('group_category')

        if session_type == 'pt' and not pt_category:
            self.add_error('pt_category', "Select a PT category for personal training.")
        if session_type == 'group' and not group_category:
            self.add_error('group_category', "Select a group category for group training.")

        # 3) DUPLICATE SCHEDULE CHECK
        # "Same schedule" = same trainer + same date + same start_time
        if date_of_schedule and start_time and end_time and trainer:
            qs = Schedule.objects.filter(
                trainer=trainer,
                date_of_schedule=date_of_schedule,
                start_time=start_time,
            )

            # If we are editing an existing schedule, ignore itself
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)

            if qs.exists():
                raise forms.ValidationError(
                    "A schedule for this trainer at this date and start time already exists."
                )

        return cleaned




class EditScheduleForm(ScheduleForm):
    class Meta(ScheduleForm.Meta):
        exclude = ['session_type']  # Don't allow changing session type after creation



  # trainer creating diets to each users

class DietForm(forms.ModelForm):
    class Meta:
        model = Diet
        fields = ['date','goal','breakfast','middle_food1','lunch','middle_food2','dinner','middle_food3','snacks', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'goal': forms.Textarea(attrs={'rows': 2}),

            'breakfast': forms.Textarea(attrs={'rows': 2}),
            'middle_food1': forms.Textarea(attrs={'rows': 2}),

            'lunch': forms.Textarea(attrs={'rows': 2}),
            'middle_food2': forms.Textarea(attrs={'rows': 2}),

            'dinner': forms.Textarea(attrs={'rows': 2}),
            'middle_food3': forms.Textarea(attrs={'rows': 2}),

            'snacks': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }



# workout plan-----------------------------------------------------------------------------------------------------------------------------------------------------



class ExerciseForm(forms.ModelForm):

    class Meta:
        model = Exercise
        fields = "__all__"


class WorkoutPlanForm(forms.ModelForm):

    class Meta:
        model = WorkoutPlan
        fields = ["name", "description", "duration_weeks"]


class WorkoutDayForm(forms.ModelForm):

    class Meta:
        model = WorkoutDay
        fields = ["day_number", "title"]


class WorkoutExerciseForm(forms.ModelForm):

    class Meta:
        model = WorkoutExercise
        fields = [
            "exercise",
            "sets",
            "reps",
            "rest_time",
            "order"
        ]


from django import forms
from .models import UserWorkout, WorkoutPlan, Login

class AssignWorkoutForm(forms.ModelForm):

    class Meta:
        model = UserWorkout
        fields = ['client', 'plan']

    def __init__(self, *args, **kwargs):
        trainer = kwargs.pop('trainer', None)
        super().__init__(*args, **kwargs)

        # ✅ Show only CLIENT users
        self.fields['client'].queryset = Login.objects.filter(
            is_client=True,
            is_trainer=False,
            is_staff=False
        )
        # ✅ Show only trainer's plans
        if trainer:
            self.fields['plan'].queryset = WorkoutPlan.objects.filter(trainer=trainer)
class WorkoutLogForm(forms.ModelForm):

    class Meta:
        model = WorkoutLog
        fields = [
            'client',
            'exercise'
        ]