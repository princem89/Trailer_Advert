from django.shortcuts import render




def dashboard(request):
    context = {}
    return render(request, 'account/dashboard.html', context)
