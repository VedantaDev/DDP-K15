from django.contrib import admin
from .models import User, Resource, Review

admin.site.register(User)
admin.site.register(Resource)
admin.site.register(Review)