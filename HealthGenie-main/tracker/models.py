from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Weight in kilograms")
    height_cm = models.IntegerField(null=True, blank=True, help_text="Height in centimeters")
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

    def calculate_bmr(self):
        """Calculate Basal Metabolic Rate using Harris-Benedict equation"""
        if not all([self.weight_kg, self.height_cm, self.age, self.gender]):
            return None

        weight = float(self.weight_kg)
        height = self.height_cm
        age = self.age

        if self.gender == 'M':
            # For men: BMR = 88.362 + (13.397 × weight) + (4.799 × height) - (5.677 × age)
            bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            # For women: BMR = 447.593 + (9.247 × weight) + (3.098 × height) - (4.330 × age)
            bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)

        return round(bmr, 2)


class Workout(models.Model):
    EXERCISE_MET_VALUES = {
        'walking': 3.3,
        'running': 10.0,
        'cycling': 6.8,
        'swimming': 7.0,
        'weight_lifting': 3.0,
        'yoga': 2.5,
        'jogging': 8.3,
        'dancing': 4.8,
        'tennis': 7.3,
        'basketball': 8.0,
        'football': 9.0,
        'skiing': 7.0,
        'hiking': 6.0,
        'aerobics': 6.0,
        'pilates': 3.0,
        'boxing': 10.0,
        'jumping_rope': 10.0,
        'elliptical': 7.0,
        'rowing': 7.0,
        'stair_climbing': 9.0,
    }

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    exercise_type = models.CharField(max_length=100)
    duration = models.IntegerField(help_text="Duration in minutes")
    calories_burned = models.IntegerField()
    workout_date = models.DateField()

    def __str__(self):
        return f"{self.user.username} - {self.exercise_type} on {self.workout_date}"

    def calculate_calories(self):
        """Calculate calories burned using MET method"""
        try:
            profile = self.user.userprofile
            if not profile.weight_kg or profile.weight_kg <= 0:
                return None

            # Get MET value for exercise type (case-insensitive)
            exercise_key = self.exercise_type.lower().replace(' ', '_')
            met_value = self.EXERCISE_MET_VALUES.get(exercise_key, 4.0)  # Default to 4.0 MET if not found

            # Calories = MET × Weight (kg) × Time (hours)
            weight = float(profile.weight_kg)
            time_hours = self.duration / 60.0
            calories = met_value * weight * time_hours

            return round(calories, 0)  # Round to nearest whole number

        except UserProfile.DoesNotExist:
            return None

class Goal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField()
    target_date = models.DateField()
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - Goal: {self.description}"
