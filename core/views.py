from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.db.models import Q
from django.core.paginator import Paginator
from .forms import CustomUserCreationForm, NeedyRegistrationForm, HelperRegistrationForm, NeedyFilterForm
from .models import Needy, Helper, UserProfile, HelpTransaction, Region

def home(request):
    """Home page view"""
    # Get some statistics for home page
    total_needy = Needy.objects.filter(status='approved').count()
    urgent_cases = Needy.objects.filter(status='approved', is_urgent=True).count()
    verified_cases = Needy.objects.filter(status='approved', is_verified=True).count()
    total_helpers = Helper.objects.count()
    
    # Get recent approved cases
    recent_cases = Needy.objects.filter(status='approved').order_by('-created_at')[:6]
    
    context = {
        'total_needy': total_needy,
        'urgent_cases': urgent_cases,
        'verified_cases': verified_cases,
        'total_helpers': total_helpers,
        'recent_cases': recent_cases,
    }
    return render(request, 'home.html', context)

def about(request):
    """About page view"""
    return render(request, 'about.html')

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('Registration successful! Please complete your profile.'))
            
            # Redirect based on user type
            if form.cleaned_data['user_type'] == 'needy':
                return redirect('needy_registration')
            else:
                return redirect('helper_registration')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    """User dashboard view"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        messages.error(request, _('Please complete your registration.'))
        return redirect('register')
    
    context = {'profile': profile}
    
    if profile.user_type == 'needy':
        needy = Needy.objects.filter(user=request.user).first()
        if needy:
            context['needy'] = needy
            context['transactions'] = HelpTransaction.objects.filter(needy=needy)
        else:
            messages.info(request, _('Please complete your needy registration.'))
            return redirect('needy_registration')
    
    elif profile.user_type == 'helper':
        helper = Helper.objects.filter(user=request.user).first()
        if helper:
            context['helper'] = helper
            context['transactions'] = HelpTransaction.objects.filter(helper=helper)
        else:
            messages.info(request, _('Please complete your helper profile.'))
            return redirect('helper_registration')
    
    return render(request, 'dashboard.html', context)

@login_required
def needy_registration(request):
    """Needy registration form"""
    profile = get_object_or_404(UserProfile, user=request.user)
    if profile.user_type != 'needy':
        messages.error(request, _('You are not registered as a needy person.'))
        return redirect('dashboard')
    
    # Check if already registered
    if Needy.objects.filter(user=request.user).exists():
        messages.info(request, _('You have already submitted your registration.'))
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = NeedyRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            needy = form.save(commit=False)
            needy.user = request.user
            needy.save()
            messages.success(request, _('Your registration has been submitted successfully! It will be reviewed by our team.'))
            return redirect('dashboard')
    else:
        form = NeedyRegistrationForm()
    
    # Get regions for dynamic forms
    regions = Region.objects.all()
    
    return render(request, 'needy/registration.html', {
        'form': form,
        'regions': regions,
    })

@login_required
def helper_registration(request):
    """Helper registration form"""
    profile = get_object_or_404(UserProfile, user=request.user)
    if profile.user_type != 'helper':
        messages.error(request, _('You are not registered as a helper.'))
        return redirect('dashboard')
    
    # Check if already registered
    if Helper.objects.filter(user=request.user).exists():
        messages.info(request, _('You have already completed your helper profile.'))
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = HelperRegistrationForm(request.POST)
        if form.is_valid():
            helper = form.save(commit=False)
            helper.user = request.user
            helper.save()
            messages.success(request, _('Your helper profile has been created successfully!'))
            return redirect('dashboard')
    else:
        form = HelperRegistrationForm()
    
    return render(request, 'helper/registration.html', {'form': form})

def needy_list(request):
    """List all needy cases with filtering"""
    needy_cases = Needy.objects.filter(status='approved')
    
    # Initialize filter form
    form = NeedyFilterForm(request.GET or None)
    
    if form.is_valid():
        # Apply filters
        category = form.cleaned_data.get('category')
        if category:
            needy_cases = needy_cases.filter(category=category)
        
        help_type = form.cleaned_data.get('help_type')
        if help_type:
            needy_cases = needy_cases.filter(help_type=help_type)
        
        region = form.cleaned_data.get('region')
        if region:
            needy_cases = needy_cases.filter(region=region)
        
        city = form.cleaned_data.get('city')
        if city:
            needy_cases = needy_cases.filter(city=city)
        
        status_filter = form.cleaned_data.get('status_filter')
        if status_filter == 'urgent':
            needy_cases = needy_cases.filter(is_urgent=True)
        elif status_filter == 'verified':
            needy_cases = needy_cases.filter(is_verified=True)
        elif status_filter == 'recent':
            needy_cases = needy_cases.order_by('-created_at')
        
        min_amount = form.cleaned_data.get('min_amount')
        if min_amount:
            needy_cases = needy_cases.filter(amount_needed__gte=min_amount)
        
        max_amount = form.cleaned_data.get('max_amount')
        if max_amount:
            needy_cases = needy_cases.filter(amount_needed__lte=max_amount)
    
    # Order by urgent first, then date
    needy_cases = needy_cases.order_by('-is_urgent', '-created_at')
    
    # Pagination
    paginator = Paginator(needy_cases, 12)
    page = request.GET.get('page')
    needy_cases_page = paginator.get_page(page)
    
    context = {
        'form': form,
        'needy_cases': needy_cases_page,
        'total_cases': needy_cases.count(),
    }
    return render(request, 'needy/list.html', context)

def needy_detail(request, pk):
    """Needy case detail view"""
    needy = get_object_or_404(Needy, pk=pk, status='approved')
    
    # Increment view count
    needy.contact_views += 1
    needy.save()
    
    # Check if user can help
    can_help = False
    if request.user.is_authenticated:
        try:
            profile = UserProfile.objects.get(user=request.user)
            if profile.user_type == 'helper':
                can_help = True
        except UserProfile.DoesNotExist:
            pass
    
    context = {
        'needy': needy,
        'can_help': can_help,
    }
    return render(request, 'needy/detail.html', context)

@login_required
def help_now(request, needy_id):
    """Initiate help process"""
    needy = get_object_or_404(Needy, pk=needy_id, status='approved')
    profile = get_object_or_404(UserProfile, user=request.user)
    
    if profile.user_type != 'helper':
        messages.error(request, _('Only helpers can offer help.'))
        return redirect('needy_detail', pk=needy_id)
    
    helper = Helper.objects.filter(user=request.user).first()
    if not helper:
        messages.error(request, _('Please complete your helper profile first.'))
        return redirect('helper_registration')
    
    if request.method == 'POST':
        # Create help transaction
        transaction = HelpTransaction.objects.create(
            helper=helper,
            needy=needy,
            help_type=needy.help_type,
            amount=needy.amount_needed if needy.help_type in ['money', 'both'] else None,
            knowledge_details=needy.knowledge_needed if needy.help_type in ['knowledge', 'both'] else '',
            status='pending'
        )
        
        # Update stats
        needy.help_count += 1
        needy.save()
        
        messages.success(request, _('Your help offer has been sent! The needy person will contact you soon.'))
        return redirect('dashboard')
    
    return render(request, 'helper/help_now.html', {'needy': needy})

def is_admin(user):
    """Check if user is admin"""
    try:
        profile = UserProfile.objects.get(user=user)
        return profile.user_type == 'admin'
    except UserProfile.DoesNotExist:
        return False

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard"""
    # Statistics
    total_needy = Needy.objects.count()
    pending_needy = Needy.objects.filter(status='pending').count()
    approved_needy = Needy.objects.filter(status='approved').count()
    verified_needy = Needy.objects.filter(is_verified=True).count()
    total_helpers = Helper.objects.count()
    total_transactions = HelpTransaction.objects.count()
    
    # Recent activity
    recent_needy = Needy.objects.order_by('-created_at')[:10]
    recent_transactions = HelpTransaction.objects.order_by('-created_at')[:10]
    
    context = {
        'total_needy': total_needy,
        'pending_needy': pending_needy,
        'approved_needy': approved_needy,
        'verified_needy': verified_needy,
        'total_helpers': total_helpers,
        'total_transactions': total_transactions,
        'recent_needy': recent_needy,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'admin/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_needy_list(request):
    """Admin view of all needy cases"""
    status_filter = request.GET.get('status', '')
    
    if status_filter:
        needy_cases = Needy.objects.filter(status=status_filter).order_by('-created_at')
    else:
        needy_cases = Needy.objects.all().order_by('-created_at')
    
    context = {
        'needy_cases': needy_cases,
        'status_filter': status_filter,
    }
    return render(request, 'admin/needy_list.html', context)

@login_required
@user_passes_test(is_admin)
def admin_approve_needy(request, needy_id):
    """Admin approve/reject needy case"""
    needy = get_object_or_404(Needy, pk=needy_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        notes = request.POST.get('notes', '')
        
        if action == 'approve':
            needy.status = 'approved'
            if request.POST.get('verify'):
                needy.is_verified = True
            needy.verification_notes = notes
            messages.success(request, _('Needy case approved successfully.'))
        elif action == 'reject':
            needy.status = 'rejected'
            needy.verification_notes = notes
            messages.success(request, _('Needy case rejected.'))
        elif action == 'verify':
            needy.is_verified = True
            needy.verification_notes = notes
            messages.success(request, _('Needy case verified.'))
        
        needy.save()
        return redirect('admin_needy_list')
    
    return render(request, 'admin/approve_needy.html', {'needy': needy})