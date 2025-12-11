from django import forms
from .models import Tool, BorrowRequest, UserProfile

class ToolForm(forms.ModelForm):
    class Meta:
        model = Tool
        # We list the fields we want the user to fill in.
        # We EXCLUDE 'owner' because the code will fill that in automatically.
        fields = [
            'name', 'category', 'tool_type', 'manufacturer', 'model_number',
            'power_source', 'battery_included', 'dimensions',
            'condition', 'borrow_type', 'max_borrow_duration',
            'requires_truck', 'consumables_policy',
            'description', 'manual_url', 'photo'
        ]
        
        # Optional: Add Bootstrap classes to make it look good instantly
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'tool_type': forms.TextInput(attrs={'class': 'form-control'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control'}),
            'model_number': forms.TextInput(attrs={'class': 'form-control'}),
            'power_source': forms.Select(attrs={'class': 'form-select'}),
            'dimensions': forms.TextInput(attrs={'class': 'form-control'}),
            'condition': forms.Select(attrs={'class': 'form-select'}),
            'borrow_type': forms.Select(attrs={'class': 'form-select'}),
            'max_borrow_duration': forms.TextInput(attrs={'class': 'form-control'}),
            'consumables_policy': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'manual_url': forms.URLInput(attrs={'class': 'form-control'}),
        }
        
class RequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = ['start_date', 'end_date', 'message']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'text', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'text', 'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Hi! Can I borrow this for the weekend?'}),
        }



class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['address', 'phone']
        widgets = {
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 123 Maple Ave'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 201-555-0199'}),
        }        