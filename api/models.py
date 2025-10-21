from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date


class Source(models.Model):
    key = models.SlugField(unique=True)
    name = models.CharField(max_length=200)
    base_url = models.URLField()
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.key})"


class Article(models.Model):
    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name="articles")
    url = models.URLField(unique=True)
    title = models.CharField(max_length=500)
    summary = models.TextField()
    content = models.TextField()
    topics = models.JSONField(default=list)
    published_at = models.DateTimeField(null=True, blank=True)
    last_scraped = models.DateTimeField(default=timezone.now)
    content_hash = models.CharField(max_length=64)

    class Meta:
        indexes = [
            models.Index(fields=["published_at"]),
            models.Index(fields=["last_scraped"]),
        ]

    def __str__(self) -> str:
        return self.title


class UserProfile(models.Model):
    """Extended user profile with additional information"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    date_of_birth = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_age(self):
        """Calculate user's current age"""
        if not self.date_of_birth:
            return None
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))

    def get_age_group(self):
        """Determine age group for personalized legal guidance"""
        age = self.get_age()
        if age is None:
            return 'Unknown'
        elif age < 18:
            return 'Minor'
        elif age < 30:
            return 'Young Adult'
        elif age < 60:
            return 'Adult'
        else:
            return 'Senior'

    def __str__(self):
        return f"{self.user.username}'s profile"
