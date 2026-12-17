from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin

# User is already registered by default in Django
# This just makes sure it's visible
admin.site.unregister(User)
admin.site.register(User, UserAdmin)