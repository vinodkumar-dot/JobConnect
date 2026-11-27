from django import forms
from .models import Job, JobApplication


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title',
            'company',
            'location',
            'salary',
            'description',
            'requirements',
        ]


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['resume', 'cover_letter']

        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Explain why you are suitable for this job...'
            }),
            'resume': forms.ClearableFileInput(attrs={
                'accept': '.pdf,.doc,.docx'
            }),
        }

        labels = {
            'resume': 'Upload Resume (PDF or DOCX)',
            'cover_letter': 'Cover Letter',
        }