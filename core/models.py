from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from phonenumber_field.modelfields import PhoneNumberField
import uuid

class Region(models.Model):
    name = models.CharField(max_length=100)
    name_am = models.CharField(max_length=100, blank=True)
    name_om = models.CharField(max_length=100, blank=True)
    name_so = models.CharField(max_length=100, blank=True)
    name_ti = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = _("Region")
        verbose_name_plural = _("Regions")

class City(models.Model):
    name = models.CharField(max_length=100)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.name}, {self.region.name}"
    
    class Meta:
        verbose_name = _("City")
        verbose_name_plural = _("Cities")

class SubCity(models.Model):
    name = models.CharField(max_length=100)
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.name}, {self.city.name}"
    
    class Meta:
        verbose_name = _("Sub-city")
        verbose_name_plural = _("Sub-cities")

class Woreda(models.Model):
    name = models.CharField(max_length=100)
    sub_city = models.ForeignKey(SubCity, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.name}, {self.sub_city.name}"
    
    class Meta:
        verbose_name = _("Woreda")
        verbose_name_plural = _("Woredas")

class UserProfile(models.Model):
    USER_TYPE_CHOICES = [
        ('needy', _('Needy')),
        ('helper', _('Helper')),
        ('admin', _('Admin')),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    phone_number = PhoneNumberField(region='ET')
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_user_type_display()}"
    
    class Meta:
        verbose_name = _("User Profile")
        verbose_name_plural = _("User Profiles")

class Needy(models.Model):
    CATEGORY_CHOICES = [
        ('individual', _('Individual')),
        ('mosque', _('Mosque')),
    ]
    
    GENDER_CHOICES = [
        ('male', _('Male')),
        ('female', _('Female')),
        ('other', _('Other')),
    ]
    
    HELP_TYPE_CHOICES = [
        ('money', _('Money')),
        ('knowledge', _('Knowledge')),
        ('both', _('Both')),
    ]
    
    STATUS_CHOICES = [
        ('pending', _('Pending Approval')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
        ('verified', _('Verified')),
        ('completed', _('Completed')),
    ]
    
    # Basic Information
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    full_name = models.CharField(max_length=200, verbose_name=_("Full Name / Mosque Name"))
    age = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0)])
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    phone_number = PhoneNumberField(region='ET')
    
    # Help Information
    reason_for_help = models.TextField(verbose_name=_("Reason for needing help"))
    help_type = models.CharField(max_length=10, choices=HELP_TYPE_CHOICES)
    amount_needed = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name=_("Amount needed (in ETB)")
    )
    knowledge_needed = models.TextField(blank=True, verbose_name=_("Type of knowledge help needed"))
    short_story = models.TextField(verbose_name=_("Short story of the situation"))
    
    # Location Information
    region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True)
    sub_city = models.ForeignKey(SubCity, on_delete=models.SET_NULL, blank=True, null=True)
    woreda = models.ForeignKey(Woreda, on_delete=models.SET_NULL, blank=True, null=True)
    
    # Uploads
    id_document = models.ImageField(upload_to='ids/', blank=True, null=True, verbose_name=_("ID or Document"))
    situation_photo = models.ImageField(upload_to='photos/', verbose_name=_("Situation/Mosque Photo"))
    
    # Status and Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_urgent = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    verification_notes = models.TextField(blank=True)
    
    # Contact Management
    contact_views = models.IntegerField(default=0)
    help_count = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Needy")
        verbose_name_plural = _("Needy Cases")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.full_name} ({self.get_category_display()})"
    
    def get_full_location(self):
        location_parts = []
        if self.region:
            location_parts.append(self.region.name)
        if self.city:
            location_parts.append(self.city.name)
        if self.sub_city:
            location_parts.append(self.sub_city.name)
        if self.woreda:
            location_parts.append(self.woreda.name)
        return " → ".join(location_parts)

class Helper(models.Model):
    HELP_TYPE_CHOICES = [
        ('money', _('Money')),
        ('knowledge', _('Knowledge')),
        ('both', _('Both')),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = PhoneNumberField(region='ET')
    help_type = models.CharField(max_length=10, choices=HELP_TYPE_CHOICES)
    skills = models.TextField(blank=True, verbose_name=_("Skills (if offering knowledge)"))
    bio = models.TextField(blank=True, verbose_name=_("Bio/Introduction"))
    
    # Location Preference
    preferred_region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True)
    preferred_city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Stats
    total_help_given = models.IntegerField(default=0)
    total_amount_donated = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Helper")
        verbose_name_plural = _("Helpers")
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_help_type_display()}"

class HelpTransaction(models.Model):
    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    
    transaction_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    helper = models.ForeignKey(Helper, on_delete=models.CASCADE, related_name='transactions')
    needy = models.ForeignKey(Needy, on_delete=models.CASCADE, related_name='transactions')
    help_type = models.CharField(max_length=10)
    amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    knowledge_details = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _("Help Transaction")
        verbose_name_plural = _("Help Transactions")
    
    def __str__(self):
        return f"Transaction {self.transaction_id}"