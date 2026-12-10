from django.http import HttpRequest, HttpResponse


def page(title: str, content: str, status: int = 200) -> HttpResponse:
    return HttpResponse(
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{title}</title>'
        '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/'
        'bootstrap@5.3.3/dist/css/bootstrap.min.css">'
        '<body class="container py-4"><nav class="mb-4">'
        '<a href="/">Главная</a> · <a href="/works/">Работы</a></nav>'
        f'<main><h1>{title}</h1>{content}</main></body></html>',
        status=status,
    )


def home(request: HttpRequest) -> HttpResponse:
    return page(
        "Сервис плановых работ",
        '<p>График технических работ, их статусы и согласования.</p>'
        '<a href="/works/">Открыть список работ</a>',
    )


def not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return page("Страница не найдена", '<a href="/">На главную</a>', 404)
