from django.urls import path
from . import views

urlpatterns = [
    path('lesson/<int:lesson_pk>/discussions/', views.lesson_discussions, name='lesson_discussions'),
    path('lesson/<int:lesson_pk>/discussions/create/', views.create_discussion, name='create_discussion'),
    path('discussion/<int:discussion_pk>/', views.discussion_detail, name='discussion_detail'),
    path('discussion/<int:discussion_pk>/reply/', views.post_reply, name='post_reply'),
    path('discussion/<int:discussion_pk>/delete/', views.delete_discussion, name='delete_discussion'),
    path('reply/<int:reply_pk>/best/', views.mark_best_answer, name='mark_best_answer'),
    path('reply/<int:reply_pk>/delete/', views.delete_reply, name='delete_reply'),
]