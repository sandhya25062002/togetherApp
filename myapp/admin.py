from django.contrib import admin
from .models import * 
# Register your models here.
class InstaUserAdmin(admin.ModelAdmin):
    list_display = ["id","username","email","created_at"]
    search_fields = ["username","email"]
    list_display_links = ["username"]
    list_per_page = 10  
    list_filter = ["created_at"]
    list_order_by_desc = ["created_at"]



class InstaPostAdmin(admin.ModelAdmin):
    list_display =  ["caption", "location","created_at"]
    search_fields = ["location"]
    list_filter = ["created_at"]
    list_order_by_desc = ["created_at"]

admin.site.register(InstaUser,InstaUserAdmin)
admin.site.register(InstaPost,InstaPostAdmin)
admin.site.register(FollowUsers)  
admin.site.register(Notification) 
admin.site.register(Like_UnLike)
admin.site.register(InstaReels)
admin.site.register(InstaStory)
admin.site.register(ChatRoom)
admin.site.register(Messages)
admin.site.register(Comment)