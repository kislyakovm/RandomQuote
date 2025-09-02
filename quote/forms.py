from django import forms
from .models import Quote


class QuoteForm(forms.ModelForm):
    class Meta:
        model = Quote
        fields = ["text", "source", "weight"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "Введите цитату"}),
            "source": forms.TextInput(attrs={"placeholder": "Источник (фильм, книга и т.д.)"}),
            "weight": forms.NumberInput(attrs={"min": 1}),
        }
        labels = {
            "text": "Цитата",
            "source": "Источник",
            "weight": "Вес (чем выше, тем чаще показывается)",
        }

    def clean_text(self):
        text = self.cleaned_data.get("text", "").strip()
        if not text:
            raise forms.ValidationError("Текст цитаты не может быть пустым.")
        # case-insensitive duplicate prevention
        if Quote.objects.filter(text__iexact=text).exists():
            raise forms.ValidationError("Такая цитата уже существует.")
        return text

    def clean_weight(self):
        weight = self.cleaned_data.get("weight")
        if weight is None or weight < 1:
            raise forms.ValidationError("Вес должен быть положительным (минимум 1).")
        return weight

    def clean(self):
        cleaned = super().clean()
        source = cleaned.get("source")
        if source:
            # Enforce at most 3 quotes per source on form level
            count = Quote.objects.filter(source__iexact=source).count()
            if count >= 3:
                self.add_error("source", "Для одного источника нельзя иметь больше трёх цитат.")
        return cleaned
