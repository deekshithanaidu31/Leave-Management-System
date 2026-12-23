
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

from .forms import LeaveApplicationForm
from .models import LeaveRequest, Notification

User = get_user_model()


# EMPLOYEE - APPLY FOR LEAVE
@login_required
def apply_leave(request):

    if request.user.role != 'EMPLOYEE':
        return redirect('manager_dashboard')

    if request.method == 'POST':

        form = LeaveApplicationForm(
            request.POST,
            request.FILES,
            user=request.user
        )

        if form.is_valid():

            leave = form.save(commit=False)
            leave.employee = request.user
            leave.save()

            # NOTIFY ALL MANAGERS
            managers = User.objects.filter(role='MANAGER')

            for manager in managers:
                Notification.objects.create(
                    recipient=manager,
                    leave_request=leave,
                    message=(
                        f"{request.user.username} submitted a new "
                        f"{leave.get_leave_type_display()} request."
                    )
                )

            messages.success(
                request,
                'Leave application submitted successfully!'
            )

            return redirect('employee_dashboard')

    else:
        form = LeaveApplicationForm(user=request.user)

    return render(
        request,
        'leaves/apply_leave.html',
        {'form': form}
    )


# MANAGER - VIEW ALL LEAVE REQUESTS
@login_required
def manage_leaves(request):

    if request.user.role != 'MANAGER':
        return redirect('employee_dashboard')

    leave_requests = LeaveRequest.objects.select_related(
        'employee'
    ).order_by('-applied_at')

    context = {
        'leave_requests': leave_requests,
        'pending_count': leave_requests.filter(status='PENDING').count(),
        'approved_count': leave_requests.filter(status='APPROVED').count(),
        'rejected_count': leave_requests.filter(status='REJECTED').count(),
    }

    return render(
        request,
        'leaves/manage_leaves.html',
        context
    )


# MANAGER - APPROVE LEAVE
@login_required
def approve_leave(request, leave_id):

    if request.user.role != 'MANAGER':
        return redirect('employee_dashboard')

    if request.method == 'POST':

        leave = get_object_or_404(
            LeaveRequest,
            id=leave_id
        )

        if leave.status == 'PENDING':

            leave.status = 'APPROVED'
            leave.save(update_fields=['status'])

            # NOTIFY EMPLOYEE
            Notification.objects.create(
                recipient=leave.employee,
                leave_request=leave,
                message=(
                    f"Your {leave.get_leave_type_display()} "
                    f"request has been approved."
                )
            )

            print("\n========== APPROVAL EMAIL DEBUG ==========")
            print("APPROVAL FUNCTION REACHED")
            print("EMPLOYEE:", leave.employee.username)
            print("EMPLOYEE EMAIL:", leave.employee.email)

            if leave.employee.email:

                subject = 'Leave Request Approved - LeaveEase'

                message = f"""
Hello {leave.employee.first_name},

Good news! Your leave request has been approved.

Leave Details:
Leave Type: {leave.get_leave_type_display()}
Start Date: {leave.start_date}
End Date: {leave.end_date}
Reason: {leave.reason}
Status: APPROVED

Thank you,
LeaveEase Team
"""

                print("SENDING APPROVAL EMAIL...")

                try:
                    result = send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [leave.employee.email],
                        fail_silently=False
                    )

                    print("EMAIL SEND RESULT:", result)
                    print("APPROVAL EMAIL PROCESSED")

                except Exception as error:
                    print("EMAIL ERROR:", error)

            else:
                print("ERROR: EMPLOYEE EMAIL IS EMPTY")

            print("==========================================\n")

            messages.success(
                request,
                'Leave request approved successfully!'
            )

    return redirect('manage_leaves')


# MANAGER - REJECT LEAVE
@login_required
def reject_leave(request, leave_id):

    if request.user.role != 'MANAGER':
        return redirect('employee_dashboard')

    if request.method == 'POST':

        leave = get_object_or_404(
            LeaveRequest,
            id=leave_id
        )

        if leave.status == 'PENDING':

            leave.status = 'REJECTED'
            leave.save(update_fields=['status'])

            # NOTIFY EMPLOYEE
            Notification.objects.create(
                recipient=leave.employee,
                leave_request=leave,
                message=(
                    f"Your {leave.get_leave_type_display()} "
                    f"request has been rejected."
                )
            )

            print("\n========== REJECTION EMAIL DEBUG ==========")
            print("REJECTION FUNCTION REACHED")
            print("EMPLOYEE:", leave.employee.username)
            print("EMPLOYEE EMAIL:", leave.employee.email)

            if leave.employee.email:

                subject = 'Leave Request Rejected - LeaveEase'

                message = f"""
Hello {leave.employee.first_name},

Your leave request has been rejected.

Leave Details:
Leave Type: {leave.get_leave_type_display()}
Start Date: {leave.start_date}
End Date: {leave.end_date}
Reason: {leave.reason}
Status: REJECTED

Please contact your manager if you need clarification.

Thank you,
LeaveEase Team
"""

                print("SENDING REJECTION EMAIL...")

                try:
                    result = send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [leave.employee.email],
                        fail_silently=False
                    )

                    print("EMAIL SEND RESULT:", result)
                    print("REJECTION EMAIL PROCESSED")

                except Exception as error:
                    print("EMAIL ERROR:", error)

            else:
                print("ERROR: EMPLOYEE EMAIL IS EMPTY")

            print("===========================================\n")

            messages.success(
                request,
                'Leave request rejected.'
            )

    return redirect('manage_leaves')
