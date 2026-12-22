from django.http import HttpResponse

def catalogHome(request):
    return HttpResponse('<h1>message showed !</h1>')

# Create your views here.
