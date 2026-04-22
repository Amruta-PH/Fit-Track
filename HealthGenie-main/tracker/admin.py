from django.contrib import admin
from .models import Workout, Goal, UserProfile

admin.site.register(Workout)
admin.site.register(Goal)
admin.site.register(UserProfile)
