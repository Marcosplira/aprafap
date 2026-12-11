from django import forms

from .models import ProjetoAcao, PublicacaoTransparencia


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
