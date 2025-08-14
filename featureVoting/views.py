from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Feature
from .forms import FeatureForm


def landing_page(request):
    return render(request, "featureVoting/landing.html")


@login_required
def feature_list(request):
    """Display all feature suggestions with sorting and search"""
    features = Feature.objects.all()

    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        features = features.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Sorting functionality
    sort_by = request.GET.get('sort', '-date_created')
    valid_sorts = ['-date_created', 'date_created', '-net_votes', 'net_votes', 'name', '-name']

    if sort_by in valid_sorts:
        if sort_by in ['-net_votes', 'net_votes']:
            # Custom sorting by net votes requires annotation
            from django.db.models import Count, F
            features = features.annotate(
                net_votes_count=Count('upvoted_by_users') - Count('downvoted_by_users')
            ).order_by('-net_votes_count' if sort_by == '-net_votes' else 'net_votes_count')
        else:
            features = features.order_by(sort_by)

    # Pagination
    paginator = Paginator(features, 10)  # Show 10 features per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'features': page_obj,  # For template compatibility
        'search_query': search_query or '',
        'current_sort': sort_by,
    }

    return render(request, 'featureVoting/feature_list.html', context)

@login_required
def add_feature(request):
    """Allow logged-in users to add new feature suggestions"""
    if request.method == 'POST':
        form = FeatureForm(request.POST)
        if form.is_valid():
            feature = form.save(commit=False)
            feature.created_by = request.user
            feature.save()
            messages.success(
                request,
                f'Feature "{feature.name}" has been successfully added!'
            )
            return redirect('feature_list')
    else:
        form = FeatureForm()

    return render(request, 'featureVoting/add_feature.html', {'form': form})

@login_required
def feature_detail(request, pk):
    """Display detailed view of a single feature"""
    feature = get_object_or_404(Feature, pk=pk)
    user_vote_status = feature.user_vote_status(request.user) if request.user.is_authenticated else 'none'

    context = {
        'feature': feature,
        'user_vote_status': user_vote_status,
    }

    return render(request, 'featureVoting/feature_detail.html', context)

@login_required
def toggle_vote(request, pk, vote_type):
    """Handle upvote/downvote toggle via AJAX or regular POST"""
    if request.method != 'POST':
        return redirect('feature_detail', pk=pk)

    feature = get_object_or_404(Feature, pk=pk)

    if vote_type == 'upvote':
        result = feature.toggle_upvote(request.user)
        if result:
            messages.success(request, f'You upvoted "{feature.name}"')
        else:
            messages.info(request, f'Removed your upvote from "{feature.name}"')

    elif vote_type == 'downvote':
        result = feature.toggle_downvote(request.user)
        if result:
            messages.success(request, f'You downvoted "{feature.name}"')
        else:
            messages.info(request, f'Removed your downvote from "{feature.name}"')

    # If it's an AJAX request, return JSON response
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.http import JsonResponse
        return JsonResponse({
            'success': True,
            'upvote_count': feature.upvote_count,
            'downvote_count': feature.downvote_count,
            'net_votes': feature.net_votes,
            'user_vote_status': feature.user_vote_status(request.user)
        })

    # Regular request - redirect back to the feature detail page
    return redirect('feature_detail', pk=pk)

def user_features(request, username=None):
    """Display features created by a specific user"""
    if username:
        from django.contrib.auth.models import User
        user = get_object_or_404(User, username=username)
        features = Feature.objects.filter(created_by=user)
        page_title = f"Features by {user.username}"
    elif request.user.is_authenticated:
        user = request.user
        features = Feature.objects.filter(created_by=user)
        page_title = "My Feature Suggestions"
    else:
        return redirect('login')

    # Pagination
    paginator = Paginator(features, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'features': page_obj,
        'page_title': page_title,
        'profile_user': user,
    }

    return render(request, 'featureVoting/user_features.html', context)
