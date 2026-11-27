from django import forms
from .models import PerfilEstudante, MatriculaTurma


class PerfilEstudanteForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, label="Nome", required=True)
    last_name = forms.CharField(max_length=150, label="Sobrenome", required=True)
    phone = forms.CharField(max_length=20, label="Telefone", required=False)

    class Meta:
        model = PerfilEstudante
        fields = ['endereco']
        widgets = {
            'endereco': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rua, Número, Bairro'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['phone'].initial = self.instance.user.phone
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        perfil = super().save(commit=commit)
        user = perfil.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone = self.cleaned_data['phone']
        if commit:
            user.save()
            perfil.save()
        return perfil


class SolicitacaoMatriculaForm(forms.Form):
    turma_id = forms.IntegerField(widget=forms.HiddenInput())
