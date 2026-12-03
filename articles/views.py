from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import connection
from .models import Article
from .forms import ArticleForm
import json


def article_list(request):
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'articles/article_list.html', {'articles': articles})

def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('article_list')
    else:
        form = ArticleForm()
    return render(request, 'articles/article_form.html', {'form': form, 'title': 'Создать статью'})

def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect('article_list')
    else:
        form = ArticleForm(instance=article)
    return render(request, 'articles/article_form.html', {'form': form, 'title': 'Редактировать статью'})

def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        article.delete()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT MAX(id) FROM articles_article;")
                max_id = cursor.fetchone()[0] or 0
                cursor.execute(f"ALTER SEQUENCE articles_article_id_seq RESTART WITH {max_id + 1};")
        except Exception as e:
            print(f"Ошибка сброса ID: {e}")

        return redirect('article_list')

    return render(request, 'articles/article_confirm_delete.html', {'article': article})

@csrf_exempt
def api_articles(request):
    if request.method == 'GET':
        return JsonResponse(list(Article.objects.values()), safe=False)
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            article = Article.objects.create(title=data.get('title'), content=data.get('content'))
            return JsonResponse({'id': article.id, 'status': 'created'}, status=201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)