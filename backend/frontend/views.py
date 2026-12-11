from django.conf import settings
from django.http import FileResponse, HttpResponse


def frontend_app(request):
    index_file = settings.FRONTEND_DIST_DIR / "index.html"
    if not index_file.is_file():
        return HttpResponse(
            "The React frontend has not been built.",
            status=503,
            content_type="text/plain",
        )
    return FileResponse(index_file.open("rb"), content_type="text/html")
