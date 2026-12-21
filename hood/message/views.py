from django.http import HttpResponse

def messageDef(request):
    return HttpResponse('<h1>message showed !</h1>')

# Create your views here.
