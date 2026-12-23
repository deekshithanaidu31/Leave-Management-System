
from datetime import date, timedelta
from calendar import month_name

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from leaves.models import LeaveRequest, LeaveBalance, Notification


# HOME PAGE
def home(request):
    return render(request, 'core/home.html')


# MAIN DASHBOARD
@login_required
def dashboard(request):

    if request.user.role == "MANAGER":
        return redirect("manager_dashboard")

    return redirect("employee_dashboard")


# EMPLOYEE DASHBOARD
@login_required
def employee_dashboard(request):

    if request.user.role != "EMPLOYEE":
        return redirect("manager_dashboard")

    today = timezone.localdate()
    current_year = today.year

    year_start = date(current_year, 1, 1)
    year_end = date(current_year, 12, 31)

    # GET YEAR-WISE LEAVE BALANCE
    balance, created = LeaveBalance.objects.get_or_create(
        employee=request.user,
        year=current_year,
        defaults={
            "casual_total": 12,
            "sick_total": 10,
            "earned_total": 15,
        }
    )

    # GET EMPLOYEE LEAVE REQUESTS
    leave_requests = LeaveRequest.objects.filter(
        employee=request.user
    ).order_by("-applied_at")

    # COUNT PENDING AND APPROVED REQUESTS
    pending_count = leave_requests.filter(
        status="PENDING"
    ).count()

    approved_count = leave_requests.filter(
        status="APPROVED"
    ).count()

    # GET CURRENT YEAR'S APPROVED AND PENDING LEAVES
    yearly_leaves = leave_requests.filter(
        status__in=["APPROVED", "PENDING"],
        start_date__lte=year_end,
        end_date__gte=year_start
    )

    casual_used = 0
    sick_used = 0
    earned_used = 0

    for leave in yearly_leaves:

        effective_start = max(leave.start_date, year_start)
        effective_end = min(leave.end_date, year_end)

        days = (effective_end - effective_start).days + 1

        if leave.leave_type == "CASUAL":
            casual_used += days

        elif leave.leave_type == "SICK":
            sick_used += days

        elif leave.leave_type == "EARNED":
            earned_used += days

    casual_remaining = max(0, balance.casual_total - casual_used)
    sick_remaining = max(0, balance.sick_total - sick_used)
    earned_remaining = max(0, balance.earned_total - earned_used)

    total_balance = (
        casual_remaining +
        sick_remaining +
        earned_remaining
    )

    # MONTHLY LEAVE SUMMARY
    monthly_summary = []

    approved_yearly_leaves = leave_requests.filter(
        status="APPROVED",
        start_date__lte=year_end,
        end_date__gte=year_start
    )

    for month in range(1, 13):

        month_start = date(current_year, month, 1)

        if month == 12:
            month_end = date(current_year, 12, 31)
        else:
            month_end = date(current_year, month + 1, 1) - timedelta(days=1)

        monthly_days = 0

        for leave in approved_yearly_leaves:

            effective_start = max(leave.start_date, month_start)
            effective_end = min(leave.end_date, month_end)

            if effective_start <= effective_end:
                monthly_days += (
                    effective_end - effective_start
                ).days + 1

        monthly_summary.append({
            "month": month_name[month],
            "days": monthly_days,
        })

    # COMPLETED LEAVES
    completed_leaves = leave_requests.filter(
        status="APPROVED",
        end_date__lt=today
    ).order_by("-end_date")

    # UPCOMING APPROVED LEAVES
    upcoming_leaves = leave_requests.filter(
        status="APPROVED",
        end_date__gte=today
    ).order_by("start_date")

    # TOTAL COMPLETED LEAVE DAYS IN CURRENT YEAR
    completed_days = 0

    for leave in approved_yearly_leaves:

        effective_start = max(leave.start_date, year_start)
        effective_end = min(
            leave.end_date,
            min(year_end, today - timedelta(days=1))
        )

        if effective_start <= effective_end:
            completed_days += (
                effective_end - effective_start
            ).days + 1

    # TOTAL UPCOMING APPROVED LEAVE DAYS IN CURRENT YEAR
    upcoming_days = 0

    for leave in approved_yearly_leaves:

        effective_start = max(leave.start_date, today, year_start)
        effective_end = min(leave.end_date, year_end)

        if effective_start <= effective_end:
            upcoming_days += (
                effective_end - effective_start
            ).days + 1

    # EMPLOYEE NOTIFICATIONS
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        'leave_request'
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    # EMPLOYEE DASHBOARD CONTEXT
    context = {
        "leave_requests": leave_requests,

        "pending_count": pending_count,
        "approved_count": approved_count,

        "leave_balance": total_balance,

        "casual_remaining": casual_remaining,
        "sick_remaining": sick_remaining,
        "earned_remaining": earned_remaining,

        "casual_used": casual_used,
        "sick_used": sick_used,
        "earned_used": earned_used,

        "monthly_summary": monthly_summary,

        "completed_leaves": completed_leaves,
        "upcoming_leaves": upcoming_leaves,

        "completed_days": completed_days,
        "upcoming_days": upcoming_days,

        "current_year": current_year,

        "notifications": notifications[:10],
        "unread_count": unread_count,
    }

    return render(
        request,
        "core/employee_dashboard.html",
        context
    )


# MANAGER DASHBOARD
@login_required
def manager_dashboard(request):

    if request.user.role != "MANAGER":
        return redirect("employee_dashboard")

    # MANAGER NOTIFICATIONS
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        'leave_request',
        'leave_request__employee'
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    context = {
        "notifications": notifications[:10],
        "unread_count": unread_count,
    }

    return render(
        request,
        "core/manager_dashboard.html",
        context
    )
