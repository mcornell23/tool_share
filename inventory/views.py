from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Tool, BorrowRequest, UserProfile
from .forms import ToolForm, RequestForm, UserProfileForm
from django.contrib.auth.decorators import login_required
from .forms import ToolForm  # Import the form we just made


def tool_gallery(request):
    # Start with ALL valid tools
    tools = Tool.objects.exclude(status='MAINTENANCE')
    
    # 1. Handle Text Search
    query = request.GET.get('q') # Gets the text from the search box
    if query:
        # Filter: Name contains query OR Manufacturer contains query OR Type contains query
        tools = tools.filter(
            Q(name__icontains=query) | 
            Q(manufacturer__icontains=query) |
            Q(tool_type__icontains=query)
        )
    
    # 2. Handle Category Filter
    category = request.GET.get('category')
    if category:
        tools = tools.filter(category=category)

    # We also pass the list of categories so we can build buttons in the HTML
    context = {
        'tools': tools,
        'categories': Tool.CATEGORY_CHOICES, 
        'active_category': category # Pass this so we can highlight the active button
    }
    return render(request, 'inventory/gallery.html', context)    
    return render(request, 'inventory/gallery.html', {'tools': tools})

def tool_detail(request, tool_id):
    tool = get_object_or_404(Tool, pk=tool_id)
    
    # 1. Handle Form Submission (Borrow Request)
    if request.method == 'POST' and request.user.is_authenticated:
        form = RequestForm(request.POST)
        if form.is_valid():
            borrow_request = form.save(commit=False)
            borrow_request.tool = tool
            borrow_request.borrower = request.user
            borrow_request.save()
            print("--- ATTEMPTING TO SEND EMAIL ---")  # <--- ADD THIS LINE HERE
	    # --- START NEW EMAIL CODE ---
            try:
                send_mail(
                    f"New Request: {tool.name}",
                    f"Hi {tool.owner.username},\n\n{request.user.username} wants to borrow your {tool.name}.\n\nMessage: {borrow_request.message}\n\nLog in to your dashboard to Approve or Deny.",
                    settings.DEFAULT_FROM_EMAIL,
                    [tool.owner.email],
                    fail_silently=False,
                )
            except Exception as e:
                print(f"Email error: {e}")
            # --- END NEW EMAIL CODE ---            
            return redirect('dashboard')
    else:
        form = RequestForm()

    # 2. Check if this user already has a pending request for this tool
    already_requested = False
    if request.user.is_authenticated:
        already_requested = BorrowRequest.objects.filter(
            tool=tool, 
            borrower=request.user, 
            status='PENDING'
        ).exists()

    context = {
        'tool': tool,
        'form': form,
        'already_requested': already_requested
    }
    return render(request, 'inventory/tool_detail.html', context)
    
def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in immediately after signing up
            login(request, user)
            return redirect('gallery')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})    

@login_required
def add_tool(request):
    if request.method == 'POST':
        # Populate the form with data and the uploaded image (request.FILES)
        form = ToolForm(request.POST, request.FILES)
        if form.is_valid():
            # Don't save to DB yet (commit=False) because we need to add the owner
            tool = form.save(commit=False)
            tool.owner = request.user
            tool.save()
            return redirect('gallery')
    else:
        form = ToolForm()

    return render(request, 'inventory/tool_form.html', {'form': form})

@login_required
@login_required
def my_dashboard(request):
    # 1. Tools I own
    user_tools = Tool.objects.filter(owner=request.user)
    
    # 2. Requests FROM me (Active only)
    # We exclude completed and denied items
    my_requests = BorrowRequest.objects.filter(borrower=request.user).exclude(status__in=['COMPLETED', 'DENIED']).order_by('-created_at')
    
    # 3. Requests TO me (Active only)
    incoming_requests = BorrowRequest.objects.filter(tool__owner=request.user).exclude(status__in=['COMPLETED', 'DENIED']).order_by('-created_at')
    
    context = {
        'tools': user_tools,
        'my_requests': my_requests,
        'incoming_requests': incoming_requests,
    }
    return render(request, 'inventory/dashboard.html', context)

@login_required
def edit_tool(request, tool_id):
    # We add owner=request.user to ensure they can't edit someone else's tool
    tool = get_object_or_404(Tool, pk=tool_id, owner=request.user)
    
    if request.method == 'POST':
        form = ToolForm(request.POST, request.FILES, instance=tool)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        # Pre-fill the form with the existing data (instance=tool)
        form = ToolForm(instance=tool)
    
    return render(request, 'inventory/tool_form.html', {'form': form, 'is_edit': True})

@login_required
def delete_tool(request, tool_id):
    # Again, strictly check ownership
    tool = get_object_or_404(Tool, pk=tool_id, owner=request.user)
    
    if request.method == 'POST':
        tool.delete()
        return redirect('dashboard')
        
    return render(request, 'inventory/tool_confirm_delete.html', {'tool': tool})
    
@login_required
def approve_request(request, request_id):
    # Get the request, but make sure the logged-in user actually owns the tool!
    borrow_request = get_object_or_404(BorrowRequest, pk=request_id, tool__owner=request.user)
    
    # 1. Update the Request Status
    borrow_request.status = 'APPROVED'
    borrow_request.save()
    
    # 2. Update the Tool Status (Mark it as lent out so no one else requests it)
    tool = borrow_request.tool
    tool.status = 'ON_LOAN'
    tool.save()
    # --- START NEW EMAIL CODE ---
    try:
        send_mail(
            f"Request Approved: {tool.name}",
            f"Good news! Your request for {tool.name} has been approved.\n\nOwner Contact: {request.user.email}",
            settings.DEFAULT_FROM_EMAIL,
            [borrow_request.borrower.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Email error: {e}")
    # --- END NEW EMAIL CODE ---    
    return redirect('dashboard')

@login_required
def deny_request(request, request_id):
    # Verify ownership again
    borrow_request = get_object_or_404(BorrowRequest, pk=request_id, tool__owner=request.user)
    
    # Just update the request status
    borrow_request.status = 'DENIED'
    borrow_request.save()
    # --- START NEW EMAIL CODE ---
    try:
        send_mail(
            f"Request Update: {borrow_request.tool.name}",
            f"Sorry, your request for {borrow_request.tool.name} was declined.",
            settings.DEFAULT_FROM_EMAIL,
            [borrow_request.borrower.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Email error: {e}")
    # --- END NEW EMAIL CODE ---    
    return redirect('dashboard')   
    
@login_required
def return_tool(request, request_id):
    # Verify ownership (Only the owner can say "I got it back")
    borrow_request = get_object_or_404(BorrowRequest, pk=request_id, tool__owner=request.user)
    
    # 1. Update the Request to show history
    borrow_request.status = 'COMPLETED'
    borrow_request.save()
    
    # 2. Make the Tool available again
    tool = borrow_request.tool
    tool.status = 'AVAILABLE'
    tool.save()
    
    return redirect('dashboard')
    
@login_required
def request_history(request):
    # 1. Past requests I made (Completed or Denied)
    my_past_requests = BorrowRequest.objects.filter(borrower=request.user, status__in=['COMPLETED', 'DENIED']).order_by('-created_at')
    
    # 2. Past requests for my tools
    incoming_past_requests = BorrowRequest.objects.filter(tool__owner=request.user, status__in=['COMPLETED', 'DENIED']).order_by('-created_at')
    
    context = {
        'my_past_requests': my_past_requests,
        'incoming_past_requests': incoming_past_requests,
    }
    return render(request, 'inventory/history.html', context)
    
@login_required
def edit_profile(request):
    # This line is crucial: It tries to get the profile, but if it doesn't exist 
    # (because we created users before profiles existed), it creates one now.
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = UserProfileForm(instance=profile)
    
    return render(request, 'inventory/profile_form.html', {'form': form})    
    
    
    