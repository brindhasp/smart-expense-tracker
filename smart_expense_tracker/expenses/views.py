import csv
import json
import datetime
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db.models import Sum, Q
from django.utils import timezone

from .models import Expense, CATEGORY_CHOICES, predict_category
from .forms import SignupForm, LoginForm, ExpenseForm, FilterForm


# ─── Auth Views ───────────────────────────────────────────────────────────────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name or user.username}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, 'expenses/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'expenses/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    today = datetime.date.today()
    expenses = Expense.objects.filter(user=request.user)

    # Stats
    total_all = expenses.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    total_today = expenses.filter(date=today).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    week_start = today - datetime.timedelta(days=today.weekday())
    total_week = expenses.filter(date__gte=week_start).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    total_month = expenses.filter(date__year=today.year, date__month=today.month).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')

    # Category breakdown for chart
    cat_data = {}
    for cat, _ in CATEGORY_CHOICES:
        total = expenses.filter(category=cat).aggregate(Sum('amount'))['amount__sum']
        if total:
            cat_data[cat] = float(total)

    # Monthly trend (last 6 months)
    monthly_trend = []
    for i in range(5, -1, -1):
        d = today.replace(day=1) - datetime.timedelta(days=i * 28)
        month_total = expenses.filter(
            date__year=d.year, date__month=d.month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        monthly_trend.append({
            'month': d.strftime('%b %Y'),
            'total': float(month_total)
        })

    recent_expenses = expenses[:5]

    context = {
        'total_all': total_all,
        'total_today': total_today,
        'total_week': total_week,
        'total_month': total_month,
        'cat_data_json': json.dumps(cat_data),
        'monthly_trend_json': json.dumps(monthly_trend),
        'recent_expenses': recent_expenses,
        'category_choices': CATEGORY_CHOICES,
    }
    return render(request, 'expenses/dashboard.html', context)


# ─── Expense CRUD ─────────────────────────────────────────────────────────────

@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)
    form = FilterForm(request.GET)
    today = datetime.date.today()

    if form.is_valid():
        filter_val = form.cleaned_data.get('filter')
        category = form.cleaned_data.get('category')
        search = form.cleaned_data.get('search')

        if filter_val == 'today':
            expenses = expenses.filter(date=today)
        elif filter_val == 'week':
            week_start = today - datetime.timedelta(days=today.weekday())
            expenses = expenses.filter(date__gte=week_start)
        elif filter_val == 'month':
            expenses = expenses.filter(date__year=today.year, date__month=today.month)

        if category:
            expenses = expenses.filter(category=category)

        if search:
            expenses = expenses.filter(
                Q(description__icontains=search) | Q(notes__icontains=search)
            )

    total = expenses.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')

    context = {
        'expenses': expenses,
        'filter_form': form,
        'total': total,
        'count': expenses.count(),
    }
    return render(request, 'expenses/expense_list.html', context)


@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            # Auto-predict category if not changed from default
            if not request.POST.get('category_manual'):
                predicted = predict_category(expense.description)
                if predicted != 'Other' or expense.category == 'Other':
                    expense.category = predicted
            expense.save()
            messages.success(request, f'Expense "{expense.description}" added successfully!')
            return redirect('expense_list')
    else:
        form = ExpenseForm()
    return render(request, 'expenses/expense_form.html', {'form': form, 'action': 'Add'})


@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense updated successfully!')
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'expenses/expense_form.html', {'form': form, 'action': 'Edit', 'expense': expense})


@login_required
def delete_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        name = expense.description
        expense.delete()
        messages.success(request, f'Expense "{name}" deleted.')
        return redirect('expense_list')
    return render(request, 'expenses/confirm_delete.html', {'expense': expense})


# ─── API: Category Prediction ─────────────────────────────────────────────────

@login_required
def predict_category_api(request):
    description = request.GET.get('description', '')
    category = predict_category(description)
    return JsonResponse({'category': category})


# ─── Reports ──────────────────────────────────────────────────────────────────

@login_required
def download_csv(request):
    expenses = Expense.objects.filter(user=request.user)

    # Apply same filters
    today = datetime.date.today()
    filter_val = request.GET.get('filter', 'all')
    category = request.GET.get('category', '')

    if filter_val == 'today':
        expenses = expenses.filter(date=today)
    elif filter_val == 'week':
        week_start = today - datetime.timedelta(days=today.weekday())
        expenses = expenses.filter(date__gte=week_start)
    elif filter_val == 'month':
        expenses = expenses.filter(date__year=today.year, date__month=today.month)

    if category:
        expenses = expenses.filter(category=category)

    response = HttpResponse(content_type='text/csv')
    filename = f"expenses_{request.user.username}_{today}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Description', 'Category', 'Amount (₹)', 'Notes'])

    total = Decimal('0')
    for e in expenses:
        writer.writerow([e.date, e.description, e.category, e.amount, e.notes or ''])
        total += e.amount

    writer.writerow([])
    writer.writerow(['', '', 'TOTAL', total, ''])

    return response
