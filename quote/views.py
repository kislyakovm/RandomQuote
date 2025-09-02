from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.db import transaction
import random

from .models import Quote
from .forms import QuoteForm


def _choose_weighted_quote():
    qs = Quote.objects.all()
    count = qs.count()
    if count == 0:
        return None
    quotes = list(qs)
    weights = [max(1, q.weight or 1) for q in quotes]
    return random.choices(quotes, weights=weights, k=1)[0]


@require_http_methods(["GET", "POST"])
def random_quote_view(request):
    if request.method == "POST":
        quote_id = request.POST.get("quote_id")
        action = request.POST.get("action")
        if quote_id and action in {"like", "dislike"}:
            quote = get_object_or_404(Quote, pk=quote_id)
            with transaction.atomic():
                if action == "like":
                    quote.like()
                else:
                    quote.dislike()
        return redirect("quote:home")

    quote = _choose_weighted_quote()
    if quote:
        quote.viewed()
    return render(request, "quote/random_quote.html", {"quote": quote})


@require_http_methods(["GET", "POST"])
def add_quote_view(request):
    if request.method == "POST":
        form = QuoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("quote:home")
    else:
        form = QuoteForm()
    return render(request, "quote/add_quote.html", {"form": form})


def top_quotes_view(request):
    top = Quote.objects.order_by("-likes", "-views", "-created_at")[:10]
    return render(request, "quote/top_quotes.html", {"quotes": top})
