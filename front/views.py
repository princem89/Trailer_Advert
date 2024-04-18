from django.shortcuts import render




def home(request):
    context = {}
    return render(request, 'front/index.html', context)



def login(request):
    context = {}
    return render(request, 'front/login.html', context)






















###
##
#
