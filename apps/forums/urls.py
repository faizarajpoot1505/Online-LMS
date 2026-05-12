from django.urls import path
from .views import (ForumPostListView, ForumPostDetailView, MarkResolvedView, PinPostView, ForumCommentView, CommentDeleteView, AcceptAnswerView)


urlpatterns = [
    path('course/<int:course_pk>/',ForumPostListView.as_view(), name='forum-posts'),
    path('course/<int:course_pk>/post/<int:post_pk>/',ForumPostDetailView.as_view(),name='forum-post-detail'),
    path('post/<int:post_pk>/resolve/',MarkResolvedView.as_view(),name='resolve-post'),
    path('post/<int:post_pk>/pin/',PinPostView.as_view(),name='pin-post'),
    path('post/<int:post_pk>/comments/',ForumCommentView.as_view(),name='post-comments'),
    path('comment/<int:comment_pk>/delete/',CommentDeleteView.as_view(),name='delete-comment'),
    path('comment/<int:comment_pk>/accept/',AcceptAnswerView.as_view(),name='accept-answer'),
    
]