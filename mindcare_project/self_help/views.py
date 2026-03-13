from django.shortcuts import render, get_object_or_404
from .models import SelfHelpContent

def index(request):
    contents = SelfHelpContent.objects.all().order_by('content_type')
    return render(request, 'self_help/index.html', {'contents': contents})

def content_detail(request, pk):
    content = get_object_or_404(SelfHelpContent, pk=pk)
    return render(request, 'self_help/detail.html', {'content': content})
