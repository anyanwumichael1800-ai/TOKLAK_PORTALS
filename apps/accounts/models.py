import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_platform_admin", True)
        return self._create_user(email, password, **extra)


class User(AbstractUser):
    """A person. One user can belong to several schools through Membership."""

    username = None
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30, blank=True)
    # Platform (Super Admin Console) access. Never granted through school roles.
    is_platform_admin = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = UserManager()

    def __str__(self):
        return self.full_name or self.email

    @property
    def is_platform_owner(self):
        owner = settings.PLATFORM_OWNER_EMAIL
        return bool(owner) and self.is_platform_admin and self.email.lower() == owner


class Permission(models.Model):
    """A permission code such as "finance.view" or "users.manage". Seeded from the
    navigation registry; assigned to roles in the database."""

    code = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=200)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return self.code


class Role(TimeStampedModel):
    """A school-scoped role. System roles are created from templates when a
    school is provisioned; schools may later add custom roles."""

    school = models.ForeignKey("tenants.School", on_delete=models.CASCADE, related_name="roles")
    key = models.SlugField(max_length=50)
    name = models.CharField(max_length=80)
    is_system = models.BooleanField(default=False)
    permissions = models.ManyToManyField(Permission, blank=True, related_name="roles")

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["school", "key"], name="uniq_role_key_per_school")]

    def __str__(self):
        return f"{self.name} ({self.school})"


class Membership(TimeStampedModel):
    """Links a user to a school with exactly one role."""

    ACTIVE = "active"
    REMOVED = "removed"
    STATUS_CHOICES = [(ACTIVE, "Active"), (REMOVED, "Removed")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    school = models.ForeignKey("tenants.School", on_delete=models.CASCADE, related_name="memberships")
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="memberships")
    # The single protected owner of the school. Cannot be removed or demoted.
    is_head = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=ACTIVE, db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "school"], name="uniq_membership_user_school"),
            models.UniqueConstraint(
                fields=["school"], condition=models.Q(is_head=True), name="one_head_per_school"
            ),
        ]

    def __str__(self):
        return f"{self.user} @ {self.school} ({self.role.name})"

    def permission_codes(self):
        if not hasattr(self, "_perm_cache"):
            self._perm_cache = frozenset(self.role.permissions.values_list("code", flat=True))
        return self._perm_cache

    def has_perm(self, code):
        return code in self.permission_codes()


def _invite_token():
    return secrets.token_urlsafe(32)


def _invite_expiry():
    return timezone.now() + timedelta(days=7)


class Invitation(TimeStampedModel):
    """Single-use, email-bound invitation into a school with a given role.
    Used for parents now (FamilyLink in Phase B adds guardian verification on top)
    and for any role an admin chooses."""

    school = models.ForeignKey("tenants.School", on_delete=models.CASCADE, related_name="invitations")
    email = models.EmailField()
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="invitations")
    token = models.CharField(max_length=64, unique=True, default=_invite_token)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    # When set, accepting the invitation links the new login to this record.
    guardian = models.ForeignKey("familylink.Guardian", null=True, blank=True, on_delete=models.CASCADE,
                                 related_name="invitations")
    student = models.ForeignKey("students.Student", null=True, blank=True, on_delete=models.CASCADE,
                                related_name="invitations")
    expires_at = models.DateTimeField(default=_invite_expiry)
    accepted_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Invite {self.email} → {self.school} as {self.role.name}"

    @property
    def is_usable(self):
        return self.accepted_at is None and self.revoked_at is None and self.expires_at > timezone.now()
