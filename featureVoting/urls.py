"""
URL configuration for featureVoting project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    # Main feature listing
    path('', views.landing_page, name='home'),
    path('dashboard/', views.feature_list, name='feature_list'),

    # Add new feature
    path('add/', views.add_feature, name='add_feature'),

    # Feature detail view
    path('feature/<int:pk>/', views.feature_detail, name='feature_detail'),

    # Voting endpoints
    path('feature/<int:pk>/vote/<str:vote_type>/', views.toggle_vote, name='toggle_vote'),

    # User-specific features
    path('my-features/', views.user_features, name='my_features'),
    path('user/<str:username>/', views.user_features, name='user_features'),
]
