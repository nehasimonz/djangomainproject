from django.shortcuts import render,redirect

from django.views import View

from shop.models import Category,Product

from shop.forms import SignupForm,LoginForm,CategoryForm,ProductForm

from django.contrib.auth import authenticate,login,logout

from django.contrib import messages

from django.contrib.auth.mixins import LoginRequiredMixin,UserPassesTestMixin
# Create your views here.

class CategoryView(View):
    def get(self,request):
        c=Category.objects.all()
        context={'category':c}
        return render(request,'categories.html',context)

class ProductView(View):
    def get(self,request,i):
        c=Category.objects.get(id=i)
        return render(request,'products.html',{'category':c})

class ProductDetail(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        context={'product':p}
        return render(request,'productdetail.html',context)


class Register(View):
    def post(self,request):
        form_instance=SignupForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        # return render(request,'register.html',{'form':form_instance})

    def get(self,request):
        form_instance=SignupForm()
        return render(request,'register.html',{'form':form_instance})

class LoginView(View):
    def post(self,request):
        form_instance=LoginForm(request.POST)
        if form_instance.is_valid():
            username=form_instance.cleaned_data['name']
            pwd=form_instance.cleaned_data['password']
            user=authenticate(username=username,password=pwd)
            if user and user.is_superuser==True:
                login(request,user)
                return redirect('shop:categories')
            elif user and user.is_superuser==False:
                login(request, user)
                return redirect('shop:categories')
            else:
                messages.error(request,'Invalid credentials')
                return render(request,'login.html',{'form':form_instance})

    def get(self,request):
        form_instance=LoginForm()
        return render(request,'login.html',{'form':form_instance})


class UserLogout(View):
    def get(self,request):
        logout(request)
        return redirect('shop:categories')


class AddCategory(View):
    def get(self,request):
        form_instance=CategoryForm()
        return render(request,'addcategory.html',{'form':form_instance})
    def post(self,request):
        form_instance=CategoryForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        return render(request, 'addcategory.html', {'form': form_instance})


class AddProduct(LoginRequiredMixin,UserPassesTestMixin,View):
    def test_func(self):
        return self.request.user.is_superuser

    def get(self,request):
        form_instance=ProductForm()
        return render(request,'addproduct.html',{'form':form_instance})

    def post(self,request):
        form_instance=ProductForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
