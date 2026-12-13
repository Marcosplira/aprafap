from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import (
    FotoGaleria,
    Noticia,
    Oportunidade,
    ProjetoAcao,
    PublicacaoTransparencia,
    SolicitacaoAcesso,
)


class AreaRestritaModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                css_class = (
                    'h-5 w-5 rounded border-gray-300 text-green-700 '
                    'focus:ring-green-600'
                )
            else:
                css_class = (
                    'mt-1 block w-full rounded-lg border border-gray-300 '
                    'bg-white px-3 py-2 text-gray-900 shadow-sm '
                    'focus:border-green-700 focus:outline-none '
                    'focus:ring-2 focus:ring-green-100'
                )
            field.widget.attrs['class'] = css_class


class PublicacaoTransparenciaForm(AreaRestritaModelForm):
    class Meta:
        model = PublicacaoTransparencia
        fields = (
            'titulo',
            'categoria',
            'descricao',
            'valor',
            'data_recebimento',
            'orgao_responsavel',
            'documento',
            'publicado',
        )
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 4}),
            'data_recebimento': forms.DateInput(attrs={'type': 'date'}),
        }


class ProjetoAcaoForm(AreaRestritaModelForm):
    class Meta:
        model = ProjetoAcao
        fields = (
            'titulo',
            'tipo',
            'resumo',
            'descricao',
            'data_inicio',
            'data_fim',
            'publicado',
        )
        widgets = {
            'resumo': forms.TextInput(attrs={
                'placeholder': 'Resumo curto que aparecerá no site',
            }),
            'descricao': forms.Textarea(attrs={'rows': 4}),
            'data_inicio': forms.DateInput(attrs={'type': 'date'}),
            'data_fim': forms.DateInput(attrs={'type': 'date'}),
        }


class NoticiaForm(AreaRestritaModelForm):
    class Meta:
        model = Noticia
        fields = (
            'titulo',
            'categoria',
            'resumo',
            'conteudo',
            'imagem',
            'publicado',
        )
        widgets = {
            'resumo': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Apresentação curta da notícia',
            }),
            'conteudo': forms.Textarea(attrs={'rows': 7}),
        }
        help_texts = {
            'imagem': (
                'JPG, PNG ou WebP, até 5 MB. Use somente imagens autorizadas '
                'para divulgação.'
            ),
        }


class OportunidadeForm(AreaRestritaModelForm):
    class Meta:
        model = Oportunidade
        fields = (
            'titulo',
            'categoria',
            'resumo',
            'descricao',
            'prazo',
            'link_inscricao',
            'publicado',
        )
        widgets = {
            'resumo': forms.Textarea(attrs={'rows': 2}),
            'descricao': forms.Textarea(attrs={'rows': 6}),
            'prazo': forms.DateInput(attrs={'type': 'date'}),
            'link_inscricao': forms.URLInput(attrs={
                'placeholder': 'https://...',
            }),
        }
        help_texts = {
            'link_inscricao': (
                'Informe o endereço oficial da oportunidade usando HTTPS.'
            ),
        }


class FotoGaleriaForm(AreaRestritaModelForm):
    class Meta:
        model = FotoGaleria
        fields = (
            'titulo',
            'categoria',
            'legenda',
            'imagem',
            'data_registro',
            'publicado',
        )
        widgets = {
            'legenda': forms.Textarea(attrs={'rows': 3}),
            'data_registro': forms.DateInput(attrs={'type': 'date'}),
        }
        help_texts = {
            'imagem': (
                'JPG, PNG ou WebP, até 5 MB. Confirme autorização para '
                'divulgação das pessoas retratadas.'
            ),
        }


class SolicitacaoAcessoForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='E-mail para contato',
    )

    class Meta:
        model = get_user_model()
        fields = ('username', 'first_name', 'last_name', 'email')
        labels = {
            'username': 'Nome de usuário',
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_fields((
            'first_name',
            'last_name',
            'email',
            'username',
            'password1',
            'password2',
        ))
        for field in self.fields.values():
            field.widget.attrs['class'] = (
                'mt-1 block w-full rounded-lg border border-gray-300 '
                'bg-white px-3 py-2 text-gray-900 shadow-sm '
                'focus:border-green-700 focus:outline-none '
                'focus:ring-2 focus:ring-green-100'
            )
        self.fields['email'].widget.attrs['autocomplete'] = 'email'
        self.fields['username'].widget.attrs['autocomplete'] = 'username'
        self.fields['password1'].widget.attrs['autocomplete'] = 'new-password'
        self.fields['password2'].widget.attrs['autocomplete'] = 'new-password'

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        user_model = get_user_model()
        if user_model.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Já existe uma conta usando este e-mail. '
                'Entre em contato com a equipe da associação.'
            )
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data['email']
        usuario.is_active = False
        usuario.is_staff = False
        usuario.is_superuser = False
        if commit:
            with transaction.atomic():
                usuario.save()
                SolicitacaoAcesso.objects.create(usuario=usuario)
        return usuario
