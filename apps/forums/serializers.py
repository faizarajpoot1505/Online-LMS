from rest_framework import serializers
from .models import ForumPost, ForumComment



class ReplySerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username',read_only=True)
    author_role = serializers.CharField(source='author.role',read_only=True)

    class Meta:
        model = ForumComment
        fields = [
            'id',
            'author_name',
            'author_role',
            'content',
            'is_accepted',
            'created_at'
        ]



class ForumCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username',read_only=True)
    author_role = serializers.CharField(source='author.role',read_only=True)
    replies = ReplySerializer(many=True, read_only=True)
    is_reply = serializers.BooleanField(read_only=True)

    class Meta:
        model = ForumComment
        fields = [
            'id',
            'author_name',
            'author_role',
            'content',
            'parent',
            'is_reply',
            'is_accepted',
            'replies',
            'created_at'
        ]
        read_only_fields = ['is_accepted']




class ForumPostListSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username',read_only=True)
    author_role = serializers.CharField(source='author.role',read_only=True)
    total_comments = serializers.IntegerField(read_only=True)

    class Meta:
        model = ForumPost
        fields = [
            'id',
            'title',
            'content',
            'author_name',
            'author_role',
            'is_pinned',
            'is_resolved',
            'total_comments',
            'created_at'
        ]




class ForumPostDetailSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username',read_only=True)
    author_role = serializers.CharField(source='author.role',read_only=True)
    comments = serializers.SerializerMethodField()
    total_comments = serializers.IntegerField(read_only=True)

    class Meta:
        model = ForumPost
        fields = [
            'id',
            'title',
            'content',
            'author_name',
            'author_role',
            'is_pinned',
            'is_resolved',
            'total_comments',
            'comments',
            'created_at',
            'updated_at'
        ]
    def get_comments(self, obj):
        top_level_comments = obj.comments.filter(parent=None)
        return ForumCommentSerializer(top_level_comments, many=True).data



class ForumPostCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = ForumPost
        fields = ['title', 'content']

    def create(self, validated_data):
        return ForumPost.objects.create(**validated_data)
    
    
    
    