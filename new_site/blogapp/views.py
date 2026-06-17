from django.contrib.syndication.views import Feed
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView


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

class ArticleDetailView(DetailView):
    model = Article

class LatestArticleFeed(Feed):
    title =  "Blog articles (latest)"
    description = "Updates on changes and addition blog articles"
    link = reverse_lazy("blogapp:article_list")

    def items(self):
        return (
            Article.objects.select_related("author", "category")
            .prefetch_related("tags")
            .defer("content")[:5]
        )
    def item_title(self, item:Article):
        return item.title

    def item_description(self, item:Article):
        return item.content[:200]
