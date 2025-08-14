from django import forms
from .models import Feature

class FeatureForm(forms.ModelForm):
    class Meta:
        model = Feature
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter feature name...',
                'maxlength': '200'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe the feature in detail...',
                'rows': 5
            })
        }
        help_texts = {
            'name': 'A clear, concise name for your feature suggestion',
            'description': 'Provide a detailed description of what this feature should do'
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # Check if a feature with this name already exists
            if Feature.objects.filter(name__iexact=name).exists():
                if not (self.instance and self.instance.pk and
                       Feature.objects.filter(name__iexact=name).exclude(pk=self.instance.pk).exists()):
                    raise forms.ValidationError('A feature with this name already exists.')
        return name

    def clean_description(self):
        description = self.cleaned_data.get('description')
        if description and len(description.strip()) < 10:
            raise forms.ValidationError('Please provide a more detailed description (at least 10 characters).')
        return description
