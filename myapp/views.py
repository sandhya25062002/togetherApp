from django.shortcuts import render,redirect
from .models import * 
from django.contrib.auth.hashers import make_password,check_password
from django.db.models import Q
from django.utils import timezone
from .utils import customeSendMail,get_or_create_chatRoom
import random
from .models import Messages as MessageModel

# Create your views here.

"""
User.objects.get(fieldname = value):
      when we expecting single result

      e.g at login time
         user.objects.get(email= email)

         get method return object

User.objects.filter(city = "ahmedabad") 

     it return queryList

User.objects.all()
      it is similar like select query in sql     
"""

def checkLoggin(view_function):
    def wrapper(request,*args,**kwargs):
        if "email" in request.session:
            try:
                uid = InstaUser.objects.get(email = request.session['email'])
                request.uid = uid 
                return view_function(request,*args,**kwargs)
            except InstaUser.DoesNotExist:
                return redirect("login")
        return redirect("login")
    
    return wrapper

def login(request):
    if request.POST:
        email = request.POST['email']
        password =request.POST['password']

        try:
            uid = InstaUser.objects.get(email = email)
            if not check_password(password,uid.password):
                context = {
                    'e_msg' : "Invalid Credentials !"
                }
                return render(request,"myapp/login.html",context)
            else:
                request.session['email'] = email 
                context = { 'uid' : uid }
                print("----------->>> home",uid)
                return redirect("home")

        except:
            context = {
                'e_msg' : "User Not Found !"
            }
            return render(request,"myapp/login.html",context)

    return render(request,'myapp/login.html')

def register(request):
    if request.POST:
        username = request.POST['username']
        email = request.POST['email']
        gender = request.POST['gender']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if InstaUser.objects.filter(username=username).exists():
            context = {
                'e_msg' : "Username Already exists !"
            }
            return render(request,"myapp/register.html",context)

        elif InstaUser.objects.filter(email = email).exists():
            context = {
                'e_msg' : "Email Already exists !"
            }
            return render(request,"myapp/register.html",context)

        elif password!= confirm_password:
            context = {
                'e_msg': "Password does not match !"
            }
            return render(request,"myapp/register.html",context)

        else:
            if gender == "male":
                img = "images/boy.png"
            elif gender == "female":
                img = "images/girl.png"

            InstaUser.objects.create(
                    username = username,
                    email = email,
                    password = make_password(password),
                    profile_pic = img ,
                    gender = gender
                    )
                    
            return redirect("login")

    return render(request,"myapp/register.html")

@checkLoggin
def home(request):
    uid = request.uid

    my_following_ids = FollowUsers.objects.filter(
        following=uid
    ).values_list('following_person', flat=True)

    suggested_users = InstaUser.objects.exclude(
        id__in=my_following_ids
    ).exclude(id=uid.id)


    my_following_users = list(FollowUsers.objects.filter(
        following=uid
    ).values_list("following_person", flat=True))

    post_all = InstaPost.objects.filter(
        user__in=my_following_users + [uid.id]
    ).order_by('-created_at')

    my_stories = InstaStory.objects.filter(
        user=uid,
        expired_at__gt=timezone.now()
    ).order_by('-created_at')

   
    story_all = InstaStory.objects.filter(
        user__id__in=my_following_users,
        expired_at__gt=timezone.now()
    ).order_by('-created_at')

    liked_post_ids = list(Like_UnLike.objects.filter(
              user_fk=uid
            ).values_list('post_fk_id', flat=True))

    stories_with_all = []
    seen_user_ids = set()

    for story in story_all:
        if story.user.id not in seen_user_ids:
            user_all_stories = [s for s in story_all if s.user.id == story.user.id]
            stories_with_all.append({
                'latest': story,
                'all': user_all_stories
            })
            seen_user_ids.add(story.user.id)

            

    context = {
        'uid': uid,
        'post_all': post_all,
        'suggested_users': suggested_users,
        'stories': stories_with_all,
        'my_stories': my_stories,
        'liked_post_ids': liked_post_ids,
    }
    return render(request, "myapp/home.html", context)

@checkLoggin
def logout(request):
    del request.session['email']
    return redirect("login")

@checkLoggin
def edit_profile(request):
    uid = request.uid 
    if request.POST:
        username = request.POST['username']
        name = request.POST['name']
        bio = request.POST['bio']
        description = request.POST['description']
        website = request.POST['website']

        uid = InstaUser.objects.get(email = request.session['email'])
        uid.username = username
        uid.name = name 
        uid.bio = bio
        uid.description = description
        uid.link = website

        if 'profile_pic' in request.FILES:
            uid.profile_pic = request.FILES['profile_pic']
        
        uid.save()
        return redirect("home")
    return render(request,"myapp/edit_profile.html",{'uid':uid})

@checkLoggin
def create_post(request):
    uid = request.uid 
    if request.POST:
        caption = request.POST['caption']
        location = request.POST['location']
        image = request.FILES['image']

        #print("--------------------->>> caption",caption)
        #print("---------------------->>> location",location)

        InstaPost.objects.create(user = uid,
                                  image = image,
                                  caption = caption,
                                  location = location)
        return redirect("home")
    return render(request,"myapp/create_post.html",{'uid':uid})


@checkLoggin
def profile(request):
    uid = request.uid
    myPost = InstaPost.objects.filter(user= uid).order_by('-created_at')


    count_post = InstaPost.objects.filter(user = uid).count()
    count_following = FollowUsers.objects.filter(following=uid).count()
    count_followers = FollowUsers.objects.filter(following_person=uid).count()

    context = {

        'uid' : uid,
        'myPost' : myPost,
        'count_following' : count_following,
        'count_followers': count_followers,
        'count_post' : count_post,
    }
    return render (request,"myapp/profile.html",context)

@checkLoggin
def following(request):
   uid = request.uid
#    users = InstaUser.objects.exclude(username = uid.username)

   follow_entries = FollowUsers.objects.filter(following=uid)

#    my_following = FollowUsers.objects.filter(following = uid).values_list("following_person_id",flat=True)
#    print("=====> my following person list :::",my_following)

   my_following = follow_entries.values_list("following_person_id", flat=True)

   query = request.GET.get("q")
   print("------------->>>query",query)

   if query:
       users = users.filter(
           Q(username__icontains = query),
           Q(name__icontains = query)
       )
       

   users = InstaUser.objects.filter(id__in=my_following)

   context = {
       'uid' : uid,
       'users' : users,
       'my_following' : my_following,
   }
   return render(request,"myapp/following.html",context)


@checkLoggin
def follow_unfollow(request,pk):
    uid = request.uid
    target_user = InstaUser.objects.get(id = pk)

    follow_person = FollowUsers.objects.filter(
                             following = uid,
                             following_person = target_user).first()
    
    if follow_person:
        print("unfollow logic here")
        follow_person.delete() # delete entry from follow model
    else:
        FollowUsers.objects.create(following = uid,
                                   following_person = target_user
                                   )
        
        Notification.objects.create(
                    sender = uid,
                    receiver = target_user,
                    message = "follow",
                    notification_type = "follow"
                    )

    next_url = request.GET.get('next', 'home')
    return redirect(next_url)

@checkLoggin
def followers(request):
    uid = request.uid
    
    print("---->>uid",uid)
    # user_id = InstaUser.objects.get(id = uid)
    # followers_list = FollowUsers.objects.filter(following_person = uid).values_list("following_id",flat=True)

    followers_list = FollowUsers.objects.filter(following_person = uid)

    # to remove follow back button

    my_following = FollowUsers.objects.filter(following = uid).values_list("following_person", flat= True)
    print("------>>> my following person",my_following)
   
    #print("------>>>> ",followers_list)

    query = request.GET.get("q")
    print("------------->>>query",query)

    if query:
       users = users.filter(
           Q(username__icontains = query),
           Q(name__icontains = query)
       )
       
    context = {
      
       'uid' : uid,
       'followers_list' : followers_list,
       'my_following' : my_following
    }
    
    return render(request,"myapp/followers.html",context)

@checkLoggin
def remove_followers(request,pk):
    uid = request.uid   # login user uid

    print("-----> pk", pk)

    target_user_follower = FollowUsers.objects.filter(id = pk).delete()
    print("=======>> my follower ",target_user_follower)

    # context = {

    #     'uid' : uid,
    #     'target_user_follower': target_user_follower
    # }

    return redirect("followers")


@checkLoggin
def notification(request):
    uid = request.uid

    all_notifications = Notification.objects.filter(receiver = uid).order_by("-created_at")

    my_following = FollowUsers.objects.filter(following = uid).values_list("following_person_id", flat=True)
    print("------>>> my following person ",my_following)
    context = {
        'uid': uid,
        'all_notifications' : all_notifications,
        'my_following': my_following
         
    }

    return render(request, "myapp/notification.html",context)

@checkLoggin
def settings(request):
    uid = request.uid
    context = {
        'uid' : uid
    }
    return render(request, "myapp/settings.html",context)


@checkLoggin
def like_unlike(request, pk):
    uid = request.uid
    post_id = InstaPost.objects.get(id = pk)

    likes = Like_UnLike.objects.filter(user_fk = uid, post_fk = post_id).first()

    if likes:
        likes.delete() # remove entry from model
    else:
        
        Like_UnLike.objects.create(user_fk = uid, post_fk = post_id) 

        if post_id.user !=  uid:
          Notification.objects.create(
            sender = uid,
            receiver = post_id.user,
            message = "liked your post.",
            notification_type = "like",
            post_fk = post_id
        )  

    return redirect("home")

@checkLoggin
def create_reel(request):
    uid = request.uid

    if request.method == 'POST':
        video = request.FILES.get('video')
        cover = request.FILES.get('cover_page')
        caption = request.POST.get('caption', '')
        location = request.POST.get('location', '')
        
        if video:
            InstaReels.objects.create(
                user=uid,           
                video=video,
                cover_page=cover,
                caption=caption,
                location=location
            )
            return redirect('reels')
    
    
    context = {
        'uid': uid
    }
    return render(request, 'myapp/create_reel.html', context)

@ checkLoggin
def reels_page(request):
    uid = request.uid
    all_reels = InstaReels.objects.all().order_by('-created_at')
    
    context = {
        'all_reels': all_reels,
        'uid': uid
    }
    return render(request, 'myapp/reels.html',context)

@checkLoggin
def create_story(request):
    uid = request.uid
    if request.method == "POST":
        image = request.FILES.get('image')
        video = request.FILES.get('video')
        caption = request.POST.get('caption', '')
        music = request.FILES.get('music')

        # validation (at least ek media hona chahiye)
        if not image and not video:
            return render(request, "myapp/create_story.html", {
                'uid': uid,
                'error': "Please upload image or video"
            })

        InstaStory.objects.create(
            user=uid,
            image=image,
            video=video,
            caption=caption,
            music=music
        )
        return redirect("home")

    context = {
        'uid' : uid,
    }
    return render(request,"myapp/create_story.html", context)

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST['email']
        try:
            uid = InstaUser.objects.get(email=email)
            otp = random.randint(100000, 999999)

            mail_sent = customeSendMail(
                "Forgot-password",
                "mail_template",
                email,
                {'otp': otp}
            )

            if mail_sent:
                uid.otp = otp
                uid.save()
                return render(request, "myapp/otp.html", {'email': email})
            else:
                return render(request, "myapp/forgot-password.html", {
                    'e_msg': "Failed to send email. Please try again."
                })

        except InstaUser.DoesNotExist:
            return render(request, "myapp/forgot-password.html", {
                'e_msg': "No account found with this email address."
            })

    return render(request, "myapp/forgot-password.html")
    
def otp_verification(request):
    if request.POST:
        email = request.POST.get('email')
        otp = ''.join(request.POST.get(f'otp{i}', '') for i in range(1, 7))  # 6 fields join karo

        try:
            uid = InstaUser.objects.get(email=email)

            if str(uid.otp) == str(otp):
                request.session['reset_email'] = email
                return render(request, "myapp/reset-password.html", {'email': email})
            else:
                return render(request, "myapp/otp.html", {
                    'email': email,
                    'e_msg': 'Invalid OTP. Please try again.'
                })

        except InstaUser.DoesNotExist:
            return redirect("forgot-password")

    return render(request, "myapp/otp.html")   




def reset_password(request):
    if request.POST:
        email = request.session.get('reset_email')  
        newpassword = request.POST.get('newpassword')
        repassword = request.POST.get('repassword')

        if not email:
            return redirect("forgot-password")

        if newpassword != repassword:
            return render(request, "myapp/reset-password.html", {
                'email': email,
                'e_msg': 'Passwords do not match!'
            })

        try:
            uid = InstaUser.objects.get(email=email)
            uid.password = make_password(newpassword)  
            uid.otp = None 
            uid.save()
            del request.session['reset_email']  
            return redirect("login")

        except InstaUser.DoesNotExist:
            return redirect("forgot-password")

    return render(request, "myapp/reset-password.html")

@checkLoggin
def chat_screen(request,pk=None):
    uid = request.uid
    sender = InstaUser.objects.get(id = uid.id)
    receiver = None
    chat_messages = None

    print("---->>> sender",sender)

    following_list = FollowUsers.objects.filter(following = sender)

    print(" ---->>>> following list by me ", following_list)

    following_users = [f.following_person for f in following_list]

    print("---->>> final following list ::: ",following_users)

    # receiver id
    if pk:  
        receiver = InstaUser.objects.get(id = pk )

        conversation_room = get_or_create_chatRoom(sender,receiver)
       
        chat_messages = MessageModel.objects.filter(chat_room=conversation_room)

        print("---->>> messages", chat_messages)

    context = {

        'uid' : uid,
        'sender' : sender,
        'following_users' : following_users,
        'receiver' : receiver,
        'messages' : chat_messages
    }

    return render(request, "myapp/chat-screen.html",context)

@checkLoggin
def send_message(request, pk):
    uid = request.uid
    if request.method == "POST":
        text = request.POST.get('text_message')
        receiver = InstaUser.objects.get(id=pk)
        conversation_room = get_or_create_chatRoom(uid, receiver)
        
        MessageModel.objects.create(
            chat_room=conversation_room,
            sender_id=uid,
            text_message=text
        )
    return redirect('chat-screen', pk=pk)

@checkLoggin
def search(request):
    uid = request.uid
    query = request.GET.get("q", "").strip()

    # ── Clear single search from history ──
    clear = request.GET.get("clear", "").strip()
    if clear:
        recent = request.session.get("recent_searches", [])
        recent = [r for r in recent if r != clear]
        request.session["recent_searches"] = recent
        return redirect("search")

    # ── Clear ALL recent searches ──
    if request.GET.get("clear_all") == "1":
        request.session["recent_searches"] = []
        return redirect("search")

    users = []

    if query:
        # Search users by username or name
        users = InstaUser.objects.filter(
            Q(username__icontains=query) | Q(name__icontains=query)
        ).exclude(id=uid.id)

        # Save to recent searches (session)
        recent = request.session.get("recent_searches", [])
        if query in recent:
            recent.remove(query)        # remove duplicate
        recent.insert(0, query)         # add to front
        recent = recent[:8]             # max 8 recent searches
        request.session["recent_searches"] = recent
        request.session.modified = True

    # For follow button state
    my_following = FollowUsers.objects.filter(following=uid).values_list("following_person_id", flat=True)
    suggested_users = InstaUser.objects.exclude(
        id__in=my_following
    ).exclude(id=uid.id)[:5]

    recent_searches = request.session.get("recent_searches", [])

    context = {
        "uid": uid,
        "query": query,
        "users": users,
        "my_following": my_following,
        "suggested_users": suggested_users,
        "recent_searches": recent_searches,
    }
    return render(request, "myapp/search.html", context)

@checkLoggin
def user_profile(request, pk):
    uid = request.uid
    profile_user = InstaUser.objects.get(id=pk)
    
    posts = InstaPost.objects.filter(user=profile_user).order_by('-created_at')
    
    followers_count = FollowUsers.objects.filter(following_person=profile_user).count()
    following_count = FollowUsers.objects.filter(following=profile_user).count()
    
    is_following = FollowUsers.objects.filter(
         following=uid,
        following_person=profile_user
    ).exists()
    
    context = {
        'uid': uid,
        'profile_user': profile_user,
        'posts': posts,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_following': is_following,
    }
    return render(request, 'myapp/user_profile.html', context)

@checkLoggin
def post_view(request, pk):
    uid = request.uid
    post = InstaPost.objects.get(id=pk)
    
    is_liked = Like_UnLike.objects.filter(user_fk=uid, post_fk=post).exists()
    likes_count = Like_UnLike.objects.filter(post_fk=post).count()
    comments = Comment.objects.filter(post=post).order_by('created_at')
    
    if request.method == 'POST':
        text = request.POST.get('comment', '').strip()
        if text:
            Comment.objects.create(user=uid, post=post, text=text)
        return redirect('post-view', pk=pk)
    
    context = {
        'uid': uid,
        'post': post,
        'is_liked': is_liked,
        'likes_count': likes_count,
        'comments': comments,
    }
    return render(request, 'myapp/post_view.html', context)


@checkLoggin
def user_followers(request, pk):
    uid = request.uid
    profile_user = InstaUser.objects.get(id=pk)
    followers_list = FollowUsers.objects.filter(following_person=profile_user)
    my_following = FollowUsers.objects.filter(following=uid).values_list("following_person", flat=True)
    
    context = {
        'uid': uid,
        'followers_list': followers_list,
        'my_following': my_following,
        'profile_user': profile_user,
    }
    return render(request, "myapp/followers.html", context)

@checkLoggin
def user_following(request, pk):
    uid = request.uid
    profile_user = InstaUser.objects.get(id=pk)
    my_following = FollowUsers.objects.filter(following=profile_user).values_list("following_person_id", flat=True)
    users = InstaUser.objects.filter(id__in=my_following)
    
    context = {
        'uid': uid,
        'users': users,
        'my_following': my_following,
        'profile_user': profile_user,
    }
    return render(request, "myapp/following.html", context)

@checkLoggin
def user_following(request, pk):
    uid = request.uid
    profile_user = InstaUser.objects.get(id=pk)
    my_following = FollowUsers.objects.filter(following=profile_user).values_list("following_person_id", flat=True)
    users = InstaUser.objects.filter(id__in=my_following)
    
    context = {
        'uid': uid,
        'users': users,
        'my_following': my_following,
        'profile_user': profile_user,
    }
    return render(request, "myapp/following.html", context)