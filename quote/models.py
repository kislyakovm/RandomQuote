from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import F


class Quote(models.Model):
    text = models.TextField(unique=True, verbose_name="Цитата")
    source = models.CharField(max_length=255, verbose_name="Источник")  # фильм, книга и т.д.
    weight = models.PositiveIntegerField(default=1, verbose_name="Вес (шанс показа)")
    likes = models.IntegerField(default=0, verbose_name="Лайки")
    dislikes = models.IntegerField(default=0, verbose_name="Дизлайки")
    views = models.IntegerField(default=0, verbose_name="Просмотры")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Цитата"
        verbose_name_plural = "Цитаты"
        ordering = ['-likes', '-created_at']

    def __str__(self):
        return f"{self.text[:50]}... — {self.source}"

    def clean(self):
        super().clean()
        # Enforce at most 3 quotes per source
        if self.source:
            qs = Quote.objects.filter(source__iexact=self.source)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.count() >= 3:
                raise ValidationError({
                    'source': "Для одного источника нельзя иметь больше трёх цитат."
                })
        # Prevent duplicates (case-insensitive) for text
        if self.text:
            dup_qs = Quote.objects.filter(text__iexact=self.text)
            if self.pk:
                dup_qs = dup_qs.exclude(pk=self.pk)
            if dup_qs.exists():
                raise ValidationError({'text': 'Такая цитата уже существует (без учёта регистра).'})
        # Weight must be >= 1
        if self.weight is None or self.weight < 1:
            raise ValidationError({'weight': 'Вес должен быть положительным (минимум 1).'})

    def save(self, *args, **kwargs):
        # Ensure validations are applied even when saving via admin or elsewhere
        self.full_clean()
        return super().save(*args, **kwargs)

    def like(self):
        Quote.objects.filter(pk=self.pk).update(likes=F('likes') + 1)
        self.refresh_from_db(fields=["likes"]) 

    def dislike(self):
        Quote.objects.filter(pk=self.pk).update(dislikes=F('dislikes') + 1)
        self.refresh_from_db(fields=["dislikes"]) 

    def viewed(self):
        Quote.objects.filter(pk=self.pk).update(views=F('views') + 1)
        self.refresh_from_db(fields=["views"]) 
