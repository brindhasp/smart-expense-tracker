from django.db import models
from django.contrib.auth.models import User


CATEGORY_CHOICES = [
    ('Food', 'Food & Dining'),
    ('Travel', 'Travel & Transport'),
    ('Shopping', 'Shopping'),
    ('Entertainment', 'Entertainment'),
    ('Health', 'Health & Medical'),
    ('Utilities', 'Utilities & Bills'),
    ('Education', 'Education'),
    ('Housing', 'Housing & Rent'),
    ('Personal', 'Personal Care'),
    ('Other', 'Other'),
]

KEYWORD_CATEGORY_MAP = {
    # Food
    'pizza': 'Food', 'burger': 'Food', 'restaurant': 'Food', 'cafe': 'Food',
    'coffee': 'Food', 'lunch': 'Food', 'dinner': 'Food', 'breakfast': 'Food',
    'swiggy': 'Food', 'zomato': 'Food', 'food': 'Food', 'meal': 'Food',
    'snack': 'Food', 'grocery': 'Food', 'groceries': 'Food', 'supermarket': 'Food',
    'bakery': 'Food', 'juice': 'Food', 'tea': 'Food', 'milk': 'Food',

    # Travel
    'uber': 'Travel', 'ola': 'Travel', 'taxi': 'Travel', 'bus': 'Travel',
    'metro': 'Travel', 'train': 'Travel', 'flight': 'Travel', 'petrol': 'Travel',
    'fuel': 'Travel', 'rapido': 'Travel', 'auto': 'Travel', 'rickshaw': 'Travel',
    'toll': 'Travel', 'parking': 'Travel', 'travel': 'Travel', 'trip': 'Travel',

    # Shopping
    'amazon': 'Shopping', 'flipkart': 'Shopping', 'myntra': 'Shopping',
    'clothes': 'Shopping', 'shoes': 'Shopping', 'shirt': 'Shopping',
    'shopping': 'Shopping', 'purchase': 'Shopping', 'buy': 'Shopping',
    'market': 'Shopping', 'mall': 'Shopping', 'store': 'Shopping',

    # Entertainment
    'netflix': 'Entertainment', 'spotify': 'Entertainment', 'movie': 'Entertainment',
    'cinema': 'Entertainment', 'game': 'Entertainment', 'youtube': 'Entertainment',
    'concert': 'Entertainment', 'show': 'Entertainment', 'theatre': 'Entertainment',
    'prime': 'Entertainment', 'hotstar': 'Entertainment', 'subscription': 'Entertainment',

    # Health
    'doctor': 'Health', 'medicine': 'Health', 'hospital': 'Health', 'pharmacy': 'Health',
    'gym': 'Health', 'health': 'Health', 'medical': 'Health', 'clinic': 'Health',
    'dental': 'Health', 'chemist': 'Health', 'yoga': 'Health', 'fitness': 'Health',

    # Utilities
    'electricity': 'Utilities', 'water': 'Utilities', 'internet': 'Utilities',
    'wifi': 'Utilities', 'phone': 'Utilities', 'mobile': 'Utilities', 'recharge': 'Utilities',
    'gas': 'Utilities', 'bill': 'Utilities', 'utility': 'Utilities', 'broadband': 'Utilities',

    # Education
    'course': 'Education', 'book': 'Education', 'tuition': 'Education',
    'school': 'Education', 'college': 'Education', 'class': 'Education',
    'udemy': 'Education', 'study': 'Education', 'exam': 'Education',
    'stationery': 'Education', 'notebook': 'Education',

    # Housing
    'rent': 'Housing', 'maintenance': 'Housing', 'repair': 'Housing',
    'furniture': 'Housing', 'home': 'Housing', 'flat': 'Housing',

    # Personal
    'salon': 'Personal', 'haircut': 'Personal', 'spa': 'Personal',
    'cosmetics': 'Personal', 'beauty': 'Personal', 'grooming': 'Personal',
}


def predict_category(description: str) -> str:
    """Predict expense category based on description keywords."""
    desc_lower = description.lower()
    for keyword, category in KEYWORD_CATEGORY_MAP.items():
        if keyword in desc_lower:
            return category
    return 'Other'


class Expense(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Other')
    date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.description} - ₹{self.amount} ({self.date})"
