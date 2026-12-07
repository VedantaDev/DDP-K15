from django.contrib import admin
from .models import User, UserProfile, Resource, Bookmark, Review

admin.site.register(User)
admin.site.register(UserProfile)
admin.site.register(Resource)
admin.site.register(Bookmark)
admin.site.register(Review)