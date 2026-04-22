from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Workout, Goal, UserProfile


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'password1': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove default help texts
        self.fields['username'].help_text = ''
        self.fields['email'].help_text = ''
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''


class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = ['exercise_type', 'duration', 'calories_burned', 'workout_date']
        widgets = {
            'workout_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'exercise_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Exercise Type'}),
            'duration': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Duration in minutes'}),
            'calories_burned': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Calories Burned (leave empty for auto-calculation)'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Make calories_burned optional since it can be auto-calculated
        self.fields['calories_burned'].required = False

    def clean(self):
        cleaned_data = super().clean()
        exercise_type = cleaned_data.get('exercise_type')
        duration = cleaned_data.get('duration')
        calories_burned = cleaned_data.get('calories_burned')

        # Auto-calculate calories if user has profile and calories not manually entered
        if self.user and exercise_type and duration and not calories_burned:
            try:
                profile = self.user.userprofile
                # Check if profile is complete
                if (profile.weight_kg and profile.weight_kg > 0 and
                    profile.height_cm and profile.age and profile.gender):
                    
                    # Create a temporary workout instance to calculate calories
                    temp_workout = Workout(
                        user=self.user,
                        exercise_type=exercise_type,
                        duration=duration,
                        calories_burned=0
                    )
                    calculated_calories = temp_workout.calculate_calories()
                    if calculated_calories is not None:
                        cleaned_data['calories_burned'] = int(calculated_calories)
            except UserProfile.DoesNotExist:
                # No profile, user must enter calories manually
                pass

        # If still no calories_burned, make it required
        if not cleaned_data.get('calories_burned'):
            raise forms.ValidationError(
                "Please enter calories burned manually, or complete your fitness profile for automatic calculation."
            )

        return cleaned_data


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['description', 'target_date', 'is_completed']
        widgets = {
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'placeholder': 'Goal description', 'rows': 3}),
            'target_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['weight_kg', 'height_cm', 'age', 'gender']
        widgets = {
            'weight_kg': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Weight (kg)', 'step': '0.1'}),
            'height_cm': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Height (cm)'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Age'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
        }
