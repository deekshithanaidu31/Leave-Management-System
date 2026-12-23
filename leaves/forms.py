
from django import forms

from .models import LeaveRequest, LeaveBalance


class LeaveApplicationForm(forms.ModelForm):

    class Meta:
        model = LeaveRequest

        fields = [
            'leave_type',
            'start_date',
            'end_date',
            'reason',
            'medical_certificate'
        ]

        widgets = {
            'start_date': forms.DateInput(attrs={
                'type': 'date'
            }),

            'end_date': forms.DateInput(attrs={
                'type': 'date'
            }),

            'reason': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Explain why you need leave...'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):

        cleaned_data = super().clean()

        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        leave_type = cleaned_data.get('leave_type')
        certificate = cleaned_data.get('medical_certificate')

        if not all([start_date, end_date, leave_type]):
            return cleaned_data

        # CHECK DATE VALIDATION
        if end_date < start_date:
            self.add_error(
                'end_date',
                'End date cannot be before start date.'
            )
            return cleaned_data

        duration = (end_date - start_date).days + 1

        # PREVENT PAST LEAVE APPLICATIONS
        from django.utils import timezone

        if start_date < timezone.localdate():
            self.add_error(
                'start_date',
                'You cannot apply for leave on past dates.'
            )
            return cleaned_data

        # MEDICAL CERTIFICATE VALIDATION
        if leave_type == 'SICK' and duration > 2 and not certificate:
            self.add_error(
                'medical_certificate',
                'Medical certificate is required for sick leave longer than 2 days.'
            )

        # PREVENT DIFFERENT YEAR APPLICATIONS
        if start_date.year != end_date.year:
            self.add_error(
                'end_date',
                'Please submit separate applications for different calendar years.'
            )
            return cleaned_data

        if not self.user:
            return cleaned_data

        # USE SELECTED APPLICATION YEAR
        application_year = start_date.year

        # CHECK OVERLAPPING PENDING OR APPROVED REQUESTS
        overlapping_requests = LeaveRequest.objects.filter(
            employee=self.user,
            status__in=['PENDING', 'APPROVED'],
            start_date__lte=end_date,
            end_date__gte=start_date
        )

        if self.instance.pk:
            overlapping_requests = overlapping_requests.exclude(
                pk=self.instance.pk
            )

        if overlapping_requests.exists():
            self.add_error(
                'start_date',
                'You already have a pending or approved leave request during these dates.'
            )
            return cleaned_data

        # GET YEAR-WISE LEAVE BALANCE
        balance, created = LeaveBalance.objects.get_or_create(
            employee=self.user,
            year=application_year,
            defaults={
                'casual_total': 12,
                'sick_total': 10,
                'earned_total': 15,
            }
        )

        # COUNT PENDING AND APPROVED LEAVES
        existing_leaves = LeaveRequest.objects.filter(
            employee=self.user,
            status__in=['PENDING', 'APPROVED'],
            leave_type=leave_type,
            start_date__year=application_year
        )

        used_days = sum(
            (leave.end_date - leave.start_date).days + 1
            for leave in existing_leaves
        )

        # CALCULATE AVAILABLE BALANCE
        if leave_type == 'CASUAL':

            available = balance.casual_total - used_days

        elif leave_type == 'SICK':

            available = balance.sick_total - used_days

        else:

            available = balance.earned_total - used_days

        # CHECK REQUESTED DAYS
        if duration > available:

            self.add_error(
                'end_date',
                f'Only {max(0, available)} days are available for this leave type in {application_year}.'
            )

        return cleaned_data
