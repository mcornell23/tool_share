from django.contrib import admin
from .models import Tool, UserProfile, BorrowRequest

class ToolAdmin(admin.ModelAdmin):
    # Added 'category' and 'tool_type' to the list view
    list_display = ('name', 'category', 'tool_type', 'owner', 'status', 'condition')
    
    # Added 'category' to the filters on the right side
    list_filter = ('category', 'status', 'borrow_type', 'power_source')
    
    search_fields = ('name', 'manufacturer', 'tool_type')
    
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ('tool', 'borrower', 'status', 'start_date', 'end_date')
    list_filter = ('status', 'created_at')    

admin.site.register(Tool, ToolAdmin)
admin.site.register(UserProfile)
admin.site.register(BorrowRequest, BorrowRequestAdmin)