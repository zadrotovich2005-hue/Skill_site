from django.core.files.storage import FileSystemStorage
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect

from new_site.settings import MAX_FILE_SIZE
from requestdataapp.forms import UserBioForm, UploadFileForm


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
    context = {
        "form": UserBioForm
    }
    return render(request, "requestdataapp/user-bio-form.html", context = context)

def upload_file(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            myfile = form.cleaned_data["file"]
            fs = FileSystemStorage()
            filename = fs.save(myfile.name, myfile)
            print("saved file", filename)
    else:
        form = UploadFileForm()

    context = {
        "form": form,
    }
    return render(request, "requestdataapp/file-upload.html",context=context)

# def upload_file(request):
#     filename = ''
#     error = ''
#
#     if request.method == 'POST' and request.FILES.get("myfile"):
#         myfile = request.FILES["myfile"]
#
#         if myfile.size > MAX_FILE_SIZE:
#             error = "Файл слишком большой"
#         else:
#             fs = FileSystemStorage()
#             filename = fs.save(myfile.name, myfile)
#
#     return render(request, "requestdataapp/file-upload.html", {
#         "filename": filename,
#         "error": error,
#     })
