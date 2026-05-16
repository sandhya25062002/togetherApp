
from django.contrib import admin
from django.urls import path
from myapp import views

urlpatterns = [
#    path('', views.home, name='home'),
#    path('about/', views.about, name='aboutpage')
 # path('',views.home,name='home'),

path('',views.login,name='login'),
path('home/',views.home,name='home'),
path('register/',views.register,name='register'),
path('edit-profile/',views.edit_profile,name='edit-profile'),
path('create-post/',views.create_post,name='create-post'),
path('profile/',views.profile,name='profile'),
path('search/',views.search,name='search'),
path('logout/',views.logout,name='logout'),
path('following/',views.following,name='following'),
path('follow_unfollow/<int:pk>',views.follow_unfollow,name='follow_unfollow'),
path('followers/',views.followers,name='followers'),
path('remove-followers/<int:pk>',views.remove_followers,name='remove-followers'),
path('notification/',views.notification,name='notification'),
path('settings/',views.settings,name='settings'),
path('like-unlike/<int:pk>',views.like_unlike,name='like-unlike'),
path('create-reel/', views.create_reel, name='create-reel'),
path('reels/', views.reels_page, name='reels'),
path('create-story/', views.create_story, name='create-story'),
path('forgot-password/', views.forgot_password, name='forgot-password'),
path('otp-verification/', views.otp_verification, name='otp-verification'),
path('reset-password/', views.reset_password, name='reset-password'),
path('chat-screen/', views.chat_screen, name='chat-screen'),
path('chat-screen/<int:pk>', views.chat_screen, name='chat-screen'),
path('send-message/<int:pk>/', views.send_message, name='send-message'),
path('user-profile/<int:pk>/', views.user_profile, name='user-profile'),
path('post/<int:pk>/', views.post_view, name='post-view'),
path('user-followers/<int:pk>/', views.user_followers, name='user-followers'),
path('user-following/<int:pk>/', views.user_following, name='user-following'),



]

