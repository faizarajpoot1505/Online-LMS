from django.db import models
from apps.users.models import User
from apps.courses.models import Course

# Create your models here.
class ForumPost(models.Model):
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name='forum_posts')
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name='forum_posts')
    title = models.CharField(max_length=300)
    content = models.TextField()
    is_pinned = models.BooleanField(default=False)  
    is_resolved = models.BooleanField(default=False) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']  

    def __str__(self):
        return f"{self.course.title} — {self.title}"

    @property
    def total_comments(self):
        return self.comments.count()




class ForumComment(models.Model):
    post = models.ForeignKey(ForumPost,on_delete=models.CASCADE,related_name='comments')
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name='forum_comments')
    content = models.TextField()
    parent = models.ForeignKey('self',on_delete=models.CASCADE,null=True,blank=True,related_name='replies')
    is_accepted = models.BooleanField(default=False)  
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"


    @property
    def is_reply(self):
        return self.parent is not None
    
    
    
    