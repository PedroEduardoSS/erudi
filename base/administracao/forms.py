from django import forms
from django.contrib.auth import authenticate
from accounts.models import User
from .models import Curso, Disciplina, Turma, PerfilFuncionario


class FuncionarioSignupForm(forms.Form):
    first_name = forms.CharField(max_length=150, label="Nome", required=True)
    last_name = forms.CharField(max_length=150, label="Sobrenome", required=True)
    username = forms.CharField(max_length=150, label="Nome de Usuário", required=True)
    email = forms.EmailField(label="E-mail Institucional", required=True)
    password = forms.CharField(label="Senha", widget=forms.PasswordInput, required=True)
    password_confirm = forms.CharField(label="Confirmar Senha", widget=forms.PasswordInput, required=True)
    
    cargo = forms.ChoiceField(choices=PerfilFuncionario.Cargo.choices, label="Cargo Institucional", required=True)
    matricula_funcional = forms.CharField(max_length=30, label="Matrícula Funcional", required=True)
    departamento = forms.CharField(max_length=100, label="Departamento/Setor", required=False, initial="Administração Escolar")

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Este nome de usuário já está em uso.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Este e-mail já está cadastrado.")
        return email

    def clean_matricula_funcional(self):
        matricula = self.cleaned_data['matricula_funcional']
        if PerfilFuncionario.objects.filter(matricula_funcional=matricula).exists():
            raise forms.ValidationError("Esta matrícula funcional já está em uso por outro funcionário.")
        return matricula

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')
        if p1 and p2 and p1 != p2:
            self.add_error('password_confirm', "As senhas não coincidem.")
        return cleaned_data

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            role=User.Role.ADMIN
        )
        PerfilFuncionario.objects.create(
            user=user,
            cargo=self.cleaned_data['cargo'],
            matricula_funcional=self.cleaned_data['matricula_funcional'],
            departamento=self.cleaned_data.get('departamento') or "Secretaria Acadêmica"
        )
        return user


class FuncionarioLoginForm(forms.Form):
    login = forms.CharField(label="Usuário ou E-mail", required=True)
    password = forms.CharField(label="Senha", widget=forms.PasswordInput, required=True)

    def clean(self):
        cleaned_data = super().clean()
        login_val = cleaned_data.get('login')
        password = cleaned_data.get('password')

        if login_val and password:
            # Tenta autenticar por username ou email
            user = authenticate(username=login_val, password=password)
            if not user and '@' in login_val:
                try:
                    user_obj = User.objects.get(email=login_val)
                    user = authenticate(username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass

            if not user:
                raise forms.ValidationError("Credenciais inválidas. Verifique seu usuário e senha.")

            if not user.is_admin_role:
                raise forms.ValidationError("Acesso negado. Esta área é restrita a funcionários da administração.")

            cleaned_data['user'] = user

        return cleaned_data


class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['nome', 'codigo', 'descricao', 'carga_horaria_total', 'ativo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Ciência da Computação'}),
            'codigo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: CC01'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'carga_horaria_total': forms.NumberInput(attrs={'class': 'form-control'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DisciplinaForm(forms.ModelForm):
    class Meta:
        model = Disciplina
        fields = ['curso', 'nome', 'codigo', 'ementa', 'carga_horaria']
        widgets = {
            'curso': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Algoritmos e Estruturas de Dados'}),
            'codigo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: AED101'}),
            'ementa': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'carga_horaria': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class TurmaForm(forms.ModelForm):
    class Meta:
        model = Turma
        fields = ['disciplina', 'codigo', 'ano', 'semestre', 'turno', 'capacidade_maxima', 'ativo']
        widgets = {
            'disciplina': forms.Select(attrs={'class': 'form-select'}),
            'codigo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: TURMA-A-2026-1'}),
            'ano': forms.NumberInput(attrs={'class': 'form-control'}),
            'semestre': forms.Select(attrs={'class': 'form-select'}),
            'turno': forms.Select(attrs={'class': 'form-select'}),
            'capacidade_maxima': forms.NumberInput(attrs={'class': 'form-control'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
