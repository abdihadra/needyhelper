from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from django.views.i18n import set_language
from django.shortcuts import redirect

def redirect_to_default_language(request):
    return redirect('/en/')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('set-language/', set_language, name='set_language'),
    path('', redirect_to_default_language),  # Redirect root to /en/
]

urlpatterns += i18n_patterns(
    path('', include('core.urls'), name='core'),
    prefix_default_language=True,
)