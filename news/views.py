import json
import os
from datetime import datetime
from itertools import groupby

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt


def coming_soon(request):
    return redirect("/news/")


def get_json_path():
    paths = [
        settings.NEWS_JSON_PATH,
        os.path.join(settings.BASE_DIR, "hypernews", "news.json"),
        os.path.join(settings.BASE_DIR, "news.json"),
    ]

    for path in paths:
        if os.path.exists(path):
            return path

    return settings.NEWS_JSON_PATH


def load_news():
    path = get_json_path()

    if not os.path.exists(path):
        return []

    with open(path, "r", encoding="utf-8") as json_file:
        return json.load(json_file)


def save_news(news):
    path = get_json_path()

    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    with open(path, "w", encoding="utf-8") as json_file:
        json.dump(news, json_file)


def article(request, link):
    news = load_news()

    for item in news:
        if item["link"] == link:
            return render(request, "list_item_page.html", item)

    raise Http404


def news_list(request):
    news = load_news()
    q = request.GET.get("q")

    if q:
        news = [
            item for item in news
            if q.lower() in item["title"].lower()
        ]

    news = sorted(news, key=lambda item: item["title"])
    news = sorted(news, key=lambda item: item["created"][:10], reverse=True)

    grouped_news = []

    for date, articles in groupby(news, key=lambda item: item["created"][:10]):
        grouped_news.append({
            "date": date,
            "articles": list(articles)
        })

    return render(request, "news_list.html", {
        "grouped_news": grouped_news,
        "q": q or "",
    })


@csrf_exempt
def news_create(request):
    if request.method == "POST":
        news = load_news()

        existing_links = [item["link"] for item in news]
        new_link = max(existing_links, default=0) + 1

        news.append({
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "text": request.POST.get("text", ""),
            "title": request.POST.get("title", ""),
            "link": new_link
        })

        save_news(news)
        return redirect("/news/")

    return render(request, "create.html")
