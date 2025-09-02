from django.test import TestCase, Client
from django.urls import reverse
from django.core.exceptions import ValidationError
from .models import Quote


class QuoteModelTests(TestCase):
    def test_duplicate_text_case_insensitive(self):
        Quote.objects.create(text="Hello", source="Movie", weight=1)
        q = Quote(text="hello", source="Book", weight=1)
        with self.assertRaises(ValidationError):
            q.full_clean()

    def test_max_three_per_source(self):
        for i in range(3):
            Quote.objects.create(text=f"T{i}", source="Same", weight=1)
        q4 = Quote(text="T3", source="Same", weight=1)
        with self.assertRaises(ValidationError):
            q4.full_clean()

    def test_counters_increment(self):
        q = Quote.objects.create(text="A", source="S", weight=1)
        q.like(); q.dislike(); q.viewed()
        q.refresh_from_db()
        self.assertEqual(q.likes, 1)
        self.assertEqual(q.dislikes, 1)
        self.assertEqual(q.views, 1)


class QuoteViewsTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_home_no_quotes(self):
        resp = self.client.get(reverse('quote:home'))
        self.assertContains(resp, "Пока нет цитат")

    def test_home_shows_quote_and_increments_view(self):
        q = Quote.objects.create(text="Test Text", source="S", weight=1)
        resp = self.client.get(reverse('quote:home'))
        self.assertContains(resp, "Test Text")
        q.refresh_from_db()
        self.assertEqual(q.views, 1)

    def test_add_quote_form(self):
        resp = self.client.post(reverse('quote:add'), data={
            'text': 'New Quote',
            'source': 'Book',
            'weight': 2,
        })
        self.assertRedirects(resp, reverse('quote:home'))
        self.assertEqual(Quote.objects.count(), 1)

    def test_like_dislike_post(self):
        q = Quote.objects.create(text="L", source="S", weight=1)
        resp = self.client.post(reverse('quote:home'), data={'quote_id': q.id, 'action': 'like'})
        self.assertRedirects(resp, reverse('quote:home'))
        q.refresh_from_db(); self.assertEqual(q.likes, 1)
        resp = self.client.post(reverse('quote:home'), data={'quote_id': q.id, 'action': 'dislike'})
        self.assertRedirects(resp, reverse('quote:home'))
        q.refresh_from_db(); self.assertEqual(q.dislikes, 1)

    def test_top_quotes_page(self):
        for i in range(12):
            # ensure we do not violate the 3-per-source constraint by using unique sources
            Quote.objects.create(text=f"Q{i}", source=f"S{i}", weight=1, likes=i)
        resp = self.client.get(reverse('quote:top'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.context['quotes']), 10)
        self.assertContains(resp, "Q11")
