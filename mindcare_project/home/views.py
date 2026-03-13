from django.shortcuts import render, redirect

def landing_view(request):
    """
    Landing page view for MindCare.
    Redirects authenticated users to the dashboard.
    Sets a session variable to track if the user has seen the landing page.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    
    # Track that landing was viewed to satisfy registration redirect logic
    request.session['viewed_landing'] = True
    return render(request, 'home.html')
