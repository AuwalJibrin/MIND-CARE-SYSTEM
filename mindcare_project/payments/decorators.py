from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def premium_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.profile.is_premium:
            return view_func(request, *args, **kwargs)
        else:
            messages.info(request, "This feature is only available for premium subscribers.")
            return redirect('payments:plans_list')
    return _wrapped_view
