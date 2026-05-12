from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import ForumPost, ForumComment
from .serializers import (
    ForumPostListSerializer,
    ForumPostDetailSerializer,
    ForumPostCreateSerializer,
    ForumCommentSerializer
)
from apps.courses.models import Course
from apps.enrollment.models import Enrollment


# Create your views here.
def is_enrolled_or_instructor(user, course):
    if user.role == 'instructor' and course.instructor == user:
        return True
    return Enrollment.objects.filter(student=user,course=course).exists()



class ForumPostListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, course_pk):
        try:
            course = Course.objects.get(pk=course_pk)
        except Course.DoesNotExist:
            return Response(
                {"error": "Course nahi mila!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if not is_enrolled_or_instructor(request.user, course):
            return Response(
                {"error": "Pehle course mein enroll karo!"},
                status=status.HTTP_403_FORBIDDEN
            )
        posts = ForumPost.objects.filter(course=course).select_related('author')
        serializer = ForumPostListSerializer(posts, many=True)
        return Response({
            "course": course.title,
            "total_posts": posts.count(),
            "posts": serializer.data
        })
    def post(self, request, course_pk):
        try:
            course = Course.objects.get(pk=course_pk)
        except Course.DoesNotExist:
            return Response(
                {"error": "Course nahi mila!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if not is_enrolled_or_instructor(request.user, course):
            return Response(
                {"error": "Pehle course mein enroll karo!"},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = ForumPostCreateSerializer(data=request.data)
        if serializer.is_valid():
            post = ForumPost.objects.create(
                course=course,
                author=request.user,
                title=serializer.validated_data['title'],
                content=serializer.validated_data['content']
            )
            return Response({
                "message": "Post ban gayi!",
                "post": ForumPostDetailSerializer(post).data
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class ForumPostDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_post(self, post_pk):
        try:
            return ForumPost.objects.get(pk=post_pk)
        except ForumPost.DoesNotExist:
            return None

    def get(self, request, course_pk, post_pk):
        post = self.get_post(post_pk)
        if not post:
            return Response(
                {"error": "Post nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ForumPostDetailSerializer(post)
        return Response(serializer.data)

    def delete(self, request, course_pk, post_pk):
        post = self.get_post(post_pk)
        if not post:
            return Response(
                {"error": "Post nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if post.author != request.user:
            return Response(
                {"error": "Ye aapki post nahi hai!"},
                status=status.HTTP_403_FORBIDDEN
            )
        post.delete()
        return Response({"message": "Post delete ho gayi!"})



class MarkResolvedView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_pk):
        try:
            post = ForumPost.objects.get(
                pk=post_pk,
                author=request.user   
            )
        except ForumPost.DoesNotExist:
            return Response(
                {"error": "Post nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        post.is_resolved = not post.is_resolved  
        post.save()
        status_text = "resolved" if post.is_resolved else "unresolved"
        return Response({
            "message": f"Post {status_text} mark ho gayi!",
            "is_resolved": post.is_resolved
        })




class PinPostView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_pk):
        try:
            post = ForumPost.objects.get(pk=post_pk)
        except ForumPost.DoesNotExist:
            return Response(
                {"error": "Post nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if request.user.role != 'instructor':
            return Response(
                {"error": "Sirf instructor pin kar sakta hai!"},
                status=status.HTTP_403_FORBIDDEN
            )
        post.is_pinned = not post.is_pinned  
        post.save()
        status_text = "pinned" if post.is_pinned else "unpinned"
        return Response({
            "message": f"Post {status_text} ho gayi!",
            "is_pinned": post.is_pinned
        })




class ForumCommentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, post_pk):
        try:
            post = ForumPost.objects.get(pk=post_pk)
        except ForumPost.DoesNotExist:
            return Response(
                {"error": "Post nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        comments = ForumComment.objects.filter(post=post,parent=None).select_related('author')
        serializer = ForumCommentSerializer(comments, many=True)
        return Response({
            "total_comments": post.total_comments,
            "comments": serializer.data
        })
    def post(self, request, post_pk):
        try:
            post = ForumPost.objects.get(pk=post_pk)
        except ForumPost.DoesNotExist:
            return Response(
                {"error": "Post nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        content = request.data.get('content', '')
        parent_id = request.data.get('parent_id', None)

        if not content:
            return Response(
                {"error": "Content khaali nahi ho sakta!"},
                status=status.HTTP_400_BAD_REQUEST
            )
        parent = None
        if parent_id:
            try:
                parent = ForumComment.objects.get(pk=parent_id)
            except ForumComment.DoesNotExist:
                return Response(
                    {"error": "Parent comment nahi mila!"},
                    status=status.HTTP_404_NOT_FOUND
                )
        comment = ForumComment.objects.create(
            post=post,
            author=request.user,
            content=content,
            parent=parent
        )
        serializer = ForumCommentSerializer(comment)
        msg = "Reply ho gayi!" if parent else "Comment ho gayi!"
        return Response({
            "message": msg,
            "comment": serializer.data
        }, status=status.HTTP_201_CREATED)




class CommentDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, comment_pk):
        try:
            comment = ForumComment.objects.get(
                pk=comment_pk,
                author=request.user
            )
        except ForumComment.DoesNotExist:
            return Response(
                {"error": "Comment nahi mila ya aapka nahi hai!"},
                status=status.HTTP_404_NOT_FOUND
            )
        comment.delete()
        return Response({"message": "Comment delete ho gaya!"})




class AcceptAnswerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, comment_pk):
        try:
            comment = ForumComment.objects.get(pk=comment_pk)
        except ForumComment.DoesNotExist:
            return Response(
                {"error": "Comment nahi mila!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if comment.post.author != request.user:
            return Response(
                {"error": "Sirf post ka author best answer mark kar sakta hai!"},
                status=status.HTTP_403_FORBIDDEN
            )
        ForumComment.objects.filter(
            post=comment.post
        ).update(is_accepted=False)
        comment.is_accepted = True
        comment.save()

        return Response({
            "message": "Best answer mark ho gaya!",
            "comment_id": comment.id
        })
        
        
        