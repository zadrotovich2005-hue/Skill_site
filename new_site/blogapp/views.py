from django.shortcuts import render
from django.views.generic import ListView

from blogapp.models import Article

class ArticleListView(ListView):
    model = Article
    context_object_name = "articles"
    paginate_by = 5

    def get_queryset(self):
        return (
            Article.objects.select_related("author", "category")
            .prefetch_related("tags")
            .defer("content")
        )