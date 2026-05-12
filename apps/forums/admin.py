from django.contrib import admin
from .models import ForumPost, ForumComment

# Register your models here.
@admin.register(ForumPost)
class ForumPostAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'course',
        'author',
        'is_pinned',
        'is_resolved',
        'created_at'
    ]
    list_filter = ['is_pinned', 'is_resolved']
    search_fields = ['title', 'author__username']


@admin.register(ForumComment)
class ForumCommentAdmin(admin.ModelAdmin):
    list_display = [
        'author',
        'post',
        'is_accepted',
        'is_reply',
        'created_at'
    ]
    list_filter = ['is_accepted']
    
    
    