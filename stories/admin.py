from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from stories.models import Story, Review

# Register your models here.
@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'author__username', 'story_preview', 'created_at')
    list_filter = ('author__username', 'created_at')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user__username', 'story__title', 'story__author__username', 'rate')
    list_filter = ('user__username', 'story__title', 'rate')


admin.site.unregister(User)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("id", "username", "password", "is_superuser")
    ordering = ("id",)
