from django.shortcuts import render


def home(request):
    return render(request, "index.html")

def services(request):
    return render(request, "services.html")    

def bridal(request):
    return render(request, "bridal.html")

def about(request):
    return render(request, "about.html")    

def contact(request):
    return render(request, "contact.html")