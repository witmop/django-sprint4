from django.urls import path

from .views import index, post_detail, category_posts,profile_view,ProfileEditView,PostCreateView,CommentCreateView,CommentDeleteView,CommentUpdateView,PostDeleteView,PostUpdateView


app_name = 'blog'


urlpatterns = [
    path('posts/create/',PostCreateView.as_view(),name='create_post'),
    path('posts/<int:post_id>/', post_detail, name='post_detail'),
    path('posts/<int:post_id>/comment/',CommentCreateView.as_view(),name='add_comment'),
    path('posts/<int:post_id>/edit_comment/<int:comment_id>/',CommentUpdateView.as_view(),name='edit_comment'),
    path('posts/<int:post_id>/delete_comment/<int:comment_id>/',CommentDeleteView.as_view(),name='delete_comment'),
    path('category/<slug:category_slug>/', category_posts,name='category_posts'),
    path('', index, name='index'),
    path('profile/<str:username>/',profile_view,name='profile'),
    path('profile/<str:username>/edit/',ProfileEditView.as_view(),name='profile_edit'),
    path('posts/<int:post_id>/edit/', PostUpdateView.as_view(), name='edit_post'),
    path('posts/<int:post_id>/delete/', PostDeleteView.as_view(), name='delete_post'),
]
