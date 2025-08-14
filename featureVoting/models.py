# featureVoting/models.py
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

class Feature(models.Model):
    name = models.CharField(max_length=200, help_text="Feature name or title")
    description = models.TextField(help_text="Detailed description of the feature")
    date_created = models.DateTimeField(default=timezone.now)

    # User who created the feature suggestion
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_features',
        help_text="User who suggested this feature"
    )

    # Many-to-many relationships for voting
    upvoted_by_users = models.ManyToManyField(
        User,
        related_name='upvoted_features',
        blank=True,
        help_text="Users who upvoted this feature"
    )

    downvoted_by_users = models.ManyToManyField(
        User,
        related_name='downvoted_features',
        blank=True,
        help_text="Users who downvoted this feature"
    )

    class Meta:
        app_label = 'featureVoting'
        ordering = ['-date_created']  # Most recent first
        verbose_name = "Feature Suggestion"
        verbose_name_plural = "Feature Suggestions"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('feature_detail', kwargs={'pk': self.pk})

    @property
    def upvote_count(self):
        """Return the number of upvotes"""
        return self.upvoted_by_users.count()

    @property
    def downvote_count(self):
        """Return the number of downvotes"""
        return self.downvoted_by_users.count()

    @property
    def net_votes(self):
        """Return the net votes (upvotes - downvotes)"""
        return self.upvote_count - self.downvote_count

    @property
    def total_votes(self):
        """Return the total number of votes"""
        return self.upvote_count + self.downvote_count

    def user_vote_status(self, user):
        """
        Check if a user has voted on this feature
        Returns: 'upvoted', 'downvoted', or 'none'
        """
        if not user.is_authenticated:
            return 'none'

        if self.upvoted_by_users.filter(id=user.id).exists():
            return 'upvoted'
        elif self.downvoted_by_users.filter(id=user.id).exists():
            return 'downvoted'
        else:
            return 'none'

    def toggle_upvote(self, user):
        """
        Toggle upvote for a user
        Returns: True if upvoted, False if removed upvote
        """
        if not user.is_authenticated:
            return False

        print(self.upvote_count)
        print(self.downvote_count)

        # Remove from downvotes if present
        self.downvoted_by_users.remove(user)

        # Toggle upvote
        if self.upvoted_by_users.filter(id=user.id).exists():
            self.upvoted_by_users.remove(user)
            return False
        else:
            self.upvoted_by_users.add(user)
            return True

    def toggle_downvote(self, user):
        """
        Toggle downvote for a user
        Returns: True if downvoted, False if removed downvote
        """
        if not user.is_authenticated:
            return False

        # Remove from upvotes if present
        self.upvoted_by_users.remove(user)

        # Toggle downvote
        if self.downvoted_by_users.filter(id=user.id).exists():
            self.downvoted_by_users.remove(user)
            return False
        else:
            self.downvoted_by_users.add(user)
            return True
