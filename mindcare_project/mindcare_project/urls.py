from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('mood/', include('mood.urls')),
    path('chat/', include('chatbot.urls')),
    path('therapy/', include('therapy.urls')),
    path('self-help/', include('self_help.urls')),
    path('payments/', include('payments.urls')),
    path('', include('home.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
