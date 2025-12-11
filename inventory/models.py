from django.db import models
from django.contrib.auth.models import User

# --- User Profile Extension ---
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)

    def __str__(self):
        return self.user.username

# --- Main Tool Model ---
class Tool(models.Model):
    # --- LEVEL 1 CATEGORIES ---
    CATEGORY_CHOICES = [
        ('GARDEN', 'Garden & Landscaping'),
        ('WOODWORK', 'Woodworking'),
        ('AUTO', 'Automotive'),
        ('HOME', 'General Home Repair'),
        ('CLEANING', 'Cleaning'),
        ('OTHER', 'Other'),
    ]

    POWER_SOURCES = [
        ('CORDED', 'Corded (Wall Plug)'),
        ('BATTERY', 'Battery Powered'),
        ('GAS', 'Gas Engine'),
        ('HAND', 'Manual / Hand Tool'),
    ]
    
    CONDITION_CHOICES = [
        ('NEW', 'Like New'),
        ('GOOD', 'Good'),
        ('FAIR', 'Fair/Ugly'),
    ]

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('ON_LOAN', 'On Loan'),
        ('MAINTENANCE', 'In Maintenance/Broken'),
    ]

    BORROW_TYPE_CHOICES = [
        ('TAKE_HOME', 'Can take home'),
        ('ON_SITE', 'Use on-site only'),
    ]

    # --- IDENTIFICATION ---
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100) # e.g. "Ryobi 10 inch Saw"
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='HOME') # Level 1
    tool_type = models.CharField(max_length=50, blank=True, help_text="e.g. Drill, Sander, Rake, Shovel") # Level 2
    
    manufacturer = models.CharField(max_length=100)
    model_number = models.CharField(max_length=100, blank=True)
    
    # --- SPECS ---
    power_source = models.CharField(max_length=20, choices=POWER_SOURCES)
    battery_included = models.BooleanField(default=False, help_text="If battery tool, is battery included?")
    dimensions = models.CharField(max_length=100, blank=True, help_text="e.g. 24x24x10 inches (approx)")
    
    # --- LOGISTICS ---
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='GOOD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    borrow_type = models.CharField(max_length=20, choices=BORROW_TYPE_CHOICES, default='TAKE_HOME')
    max_borrow_duration = models.CharField(max_length=50, blank=True, help_text="e.g. 2 days, 1 week, Weekend only")
    
    requires_truck = models.BooleanField(default=False, help_text="Check if tool is too big for a car")
    consumables_policy = models.TextField(blank=True, help_text="e.g. Borrower must buy their own sandpaper")
    
    # --- EXTRAS ---
    description = models.TextField(blank=True, help_text="Describe quirks, history, or usage tips")
    manual_url = models.URLField(blank=True, help_text="Link to PDF manual or YouTube safety video")
    photo = models.ImageField(upload_to='tool_photos/', blank=True)

    def __str__(self):
        return f"{self.name} -- {self.owner.username}"
        
class BorrowRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('DENIED', 'Denied'),
        ('COMPLETED', 'Returned'),
    ]

    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='requests')
    borrower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrow_requests')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Request Details
    start_date = models.DateField(help_text="When do you need it?")
    end_date = models.DateField(help_text="When will you return it?")
    message = models.TextField(blank=True, help_text="Note to owner (e.g. 'Need for a weekend project')")
    
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')

    def __str__(self):
        return f"{self.borrower.username} requests {self.tool.name}"