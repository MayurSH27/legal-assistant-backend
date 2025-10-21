from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import Article, Source, UserProfile


class SourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Source
        fields = ["key", "name", "base_url"]


class ArticleSerializer(serializers.ModelSerializer):
    source = SourceSerializer()

    class Meta:
        model = Article
        fields = [
            "title",
            "summary",
            "url",
            "source",
            "published_at",
            "topics",
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()
    age_group = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ['date_of_birth', 'age', 'age_group', 'created_at']

    def get_age(self, obj):
        return obj.get_age()

    def get_age_group(self, obj):
        return obj.get_age_group()


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)
    date_of_birth = serializers.DateField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ['email', 'password', 'password_confirm', 'first_name', 'last_name', 'date_of_birth']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({"email": "Email already exists"})
        
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        date_of_birth = validated_data.pop('date_of_birth', None)
        
        # Use email as username
        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        
        # Create user profile
        UserProfile.objects.create(user=user, date_of_birth=date_of_birth)
        
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if email and password:
            # Find user by email
            try:
                user = User.objects.get(email=email)
                user = authenticate(username=user.username, password=password)
            except User.DoesNotExist:
                user = None

            if not user:
                raise serializers.ValidationError("Invalid email or password")
            
            data['user'] = user
            return data
        else:
            raise serializers.ValidationError("Must include email and password")

