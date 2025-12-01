from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from .models import Needy, Helper, UserProfile, Region, City, SubCity, Woreda

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    phone_number = forms.CharField(max_length=20, required=True)
    user_type = forms.ChoiceField(
        choices=[('needy', _('Needy')), ('helper', _('Helper'))],
        widget=forms.RadioSelect
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                user_type=self.cleaned_data['user_type'],
                phone_number=self.cleaned_data['phone_number']
            )
        return user

class NeedyRegistrationForm(forms.ModelForm):
    class Meta:
        model = Needy
        exclude = ['user', 'status', 'is_verified', 'verification_notes', 'contact_views', 'help_count']
        widgets = {
            'reason_for_help': forms.Textarea(attrs={'rows': 3, 'placeholder': _('Describe why you need help...')}),
            'short_story': forms.Textarea(attrs={'rows': 5, 'placeholder': _('Tell us your story...')}),
            'knowledge_needed': forms.Textarea(attrs={'rows': 3, 'placeholder': _('What kind of knowledge or skills do you need?')}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.TextInput) or isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = 'form-control'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'

class HelperRegistrationForm(forms.ModelForm):
    class Meta:
        model = Helper
        fields = ['phone_number', 'help_type', 'skills', 'bio', 'preferred_region', 'preferred_city']
        widgets = {
            'skills': forms.Textarea(attrs={'rows': 3, 'placeholder': _('List your skills and expertise...')}),
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': _('Tell us about yourself and why you want to help...')}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.TextInput) or isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = 'form-control'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'

class NeedyFilterForm(forms.Form):
    category = forms.ChoiceField(
        choices=[('', _('All Categories'))] + Needy.CATEGORY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    help_type = forms.ChoiceField(
        choices=[('', _('All Help Types'))] + Needy.HELP_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    region = forms.ModelChoiceField(
        queryset=Region.objects.all(),
        required=False,
        empty_label=_('All Regions'),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    city = forms.ModelChoiceField(
        queryset=City.objects.all(),
        required=False,
        empty_label=_('All Cities'),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    status_filter = forms.ChoiceField(
        choices=[
            ('', _('All Cases')),
            ('urgent', _('Urgent Cases')),
            ('verified', _('Verified Cases')),
            ('recent', _('Recently Added')),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    min_amount = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': _('Min Amount (ETB)')})
    )
    
    max_amount = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': _('Max Amount (ETB)')})
    )