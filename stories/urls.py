from django.urls import path
from stories.views import homePageView, addStoryView, reviewsView, addReviewView, deleteReviewView

urlpatterns = [
    path('', homePageView, name='home'),
    path('add-story/', addStoryView, name='add-story'),
    path('reviews/<str:username>/', reviewsView, name='reviews'),
    path('add-review/', addReviewView, name='add-review'),
    path('delete-review/', deleteReviewView, name='delete-review'),
]
