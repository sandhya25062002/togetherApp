from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.db.models import Q
from .models import *


def customeSendMail(subject, template, to, context):
    try:
     template_str = 'myapp/'+ template+'.html'

     html_message = render_to_string(template_str, context)
     plain_message = f"Your OTP is: {context.get('otp', '')}"
     from_email = 'vermasandhya4964@gmail.com'

     send_mail(subject,plain_message,from_email, [to],html_message= html_message)
     return True 

    except Exception as e:
        print("Mail Error:", e)
        return False  
    

def get_or_create_chatRoom(user1,user2):

    conversation = ChatRoom.objects.filter(

         Q(user1=user1, user2=user2) |
         Q(user1=user2, user2=user1)
    ).first()

    if conversation:
        return conversation
    
    ChatRoom.objects.create(user1 = user1,user2 = user2)
