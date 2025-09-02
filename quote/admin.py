from django.contrib import admin
from .models import Quote


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ("short_text", "source", "weight", "likes", "dislikes", "views", "created_at")
    list_filter = ("source",)
    search_fields = ("text", "source")
    ordering = ("-likes", "-created_at")

    def short_text(self, obj: Quote):
        return (obj.text[:60] + '…') if len(obj.text) > 60 else obj.text
    short_text.short_description = "Цитата"
