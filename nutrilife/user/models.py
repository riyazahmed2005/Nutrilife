from django.db import models
from django.contrib.auth.models import User

# Create your models here.





class UserProfile(models.Model):

    TIER_CHOICES = [
        ('N', 'Normal'),
        ('S', 'Special'),
        ('P', 'Premium')
    ]

    # One-to-one relation with Django's built-in User
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)

    economic_tier = models.CharField(
        max_length=1,
        choices=TIER_CHOICES,
        default='N'
    )

    profile_complete = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} Profile"



class FamilyMember(models.Model):

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]

    RELATION_CHOICES = [
        ('self', 'Self'),
        ('spouse', 'Spouse'),
        ('child', 'Child'),
        ('parent', 'Parent'),
        ('other', 'Other')
    ]

    profile = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='family_members'
    )

    name = models.CharField(max_length=100)

    relation = models.CharField(
        max_length=10,
        choices=RELATION_CHOICES
    )

    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES
    )

    age = models.PositiveIntegerField()

    weight_kg = models.FloatField()
    height_cm = models.FloatField()

    bmi = models.FloatField(blank=True, null=True)

    # Health-related fields (PostgreSQL JSON support)
    health_conditions = models.JSONField(default=list, blank=True)
    dietary_restrictions = models.JSONField(default=list, blank=True)
    favorite_foods = models.JSONField(default=list, blank=True)
    allergies = models.JSONField(default=list, blank=True)

    favorite_vegetables = models.JSONField(default=list, blank=True)
    favorite_fruits = models.JSONField(default=list, blank=True)

    is_school_going = models.BooleanField(default=False)
    school_name = models.CharField(max_length=200, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


    def save(self, *args, **kwargs):
        if self.weight_kg and self.height_cm:
            height_m = self.height_cm / 100
            self.bmi = round(self.weight_kg / (height_m ** 2), 2)
        super().save(*args, **kwargs)

    def bmi_category(self):
        if self.bmi is None:
            return "Not Calculated"
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        return "Obese"

    def __str__(self):
        return f"{self.name} ({self.relation})"
