from django.core.files.storage import FileSystemStorage
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect

MAX_FILE_SIZE = 1*1024*1024

# Create your views here.
def process_get_view(request: HttpRequest) -> HttpResponse:
    a = request.GET.get("a","")
    b = request.GET.get("b", "")
    result = a + b
    context = {
        "a": a,
        "b": b,
        "result": result,
    }
    return render(request, "requestdataapp/request-query-params.html", context=context)


def user_form(request: HttpRequest) -> HttpResponse:
    return render(request, "requestdataapp/user-bio-form.html")

def upload_file(request):
    filename = ''
    error = ''

    if request.method == 'POST' and request.FILES.get("myfile"):
        myfile = request.FILES["myfile"]

        if myfile.size > MAX_FILE_SIZE:
            error = "Файл слишком большой"
        else:
            fs = FileSystemStorage()
            filename = fs.save(myfile.name, myfile)

    return render(request, "requestdataapp/file-upload.html", {
        "filename": filename,
        "error": error,
    })
