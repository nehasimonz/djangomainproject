from django.shortcuts import render,redirect

from django.views import View

from shop.models import Product
from cart.models import Cart,Order_items,Order

from cart.forms import OrderForm

from django.contrib import messages

from django.contrib.auth.models import User

from django.contrib.auth import login

import razorpay


# Create your views here.
class AddtoCart(View):
     def get(self,request,i):
         p=Product.objects.get(id=i)
         u=request.user #logged in user
         try:
             c=Cart.objects.get(user=u,product=p)   # if cart object for particular product exists
             c.quantity+=1  #increment by 1
             c.save()
         except:
             c=Cart.objects.create(user=u,product=p,quantity=1) # creates a new record in cart
             c.save()

         return redirect('cart:cartview')


class CartView(View):
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        total=0
        for i in c:
            total+=i.quantity*i.product.price   # to find the subtotal sum
        context={'cart':c,'total':total}
        return render(request,'cart.html',context)


class CartDecrement(View):
    def get(self,request,i):
        print("Decrement called for product id:", i)
        u=request.user
        p=Product.objects.get(id=i)
        try:
            c=Cart.objects.get(user=u,product=p)
            if c.quantity>1:
                c.quantity-=1
                c.save()
            else:
                c.delete()
        except:
            pass
        return redirect('cart:cartview')



def check_stock(c):
    stock=True
    for i in c:
        if i.product.stock < i.quantity:
            stock=False
            break
    return stock

class CheckOut(View):
    def post(self,request):
        print(request.POST)
        u=request.user
        c = Cart.objects.filter(user=u)
        stock = check_stock(c)
        if stock:
            form_instance=OrderForm(request.POST)
            if form_instance.is_valid():
                o=form_instance.save(commit=False)
                o.user=u
                o.save()

                #Total amount
                total=0
                for i in c:
                    total+=i.quantity*i.product.price

                for i in c:
                    order=Order_items.objects.create(order=o,product=i.product,quantity=i.quantity)
                    order.save()

                if o.payment_method == "online":
                    # razorpay client connection
                    client=razorpay.Client(auth=('rzp_test_RMwIHEIh3dsfQ6','icKiasnRXCYUibjV5IdjVH4R'))
                    # place order
                    response_payment=client.order.create(dict(amount=total*100,currency='INR'))
                    print(response_payment)
                    order_id=response_payment['id']
                    o.order_id = order_id
                    o.amount=total
                    o.save()
                    context={'payment':response_payment}
                    return render(request,'payment.html',context)

                elif o.payment_method=="COD":
                    o.is_ordered=True
                    o.amount=total
                    o.save()

                    items=Order_items.objects.filter(order=o)
                    for i in items:
                        i.product.stock-=i.quantity
                        i.product.save()
                    c.delete()

                else:
                    pass

        else:
            messages.error(request,"Currently items not available, please try again later")

        return render(request,'payment.html')

    def get(self,request):
        form_instance=OrderForm()
        return render(request,'checkout.html',{'form':form_instance})



from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

@method_decorator(csrf_exempt,name="dispatch")

class PaymentSuccess(View):
    def post(self,request,i):
        u=User.objects.get(username=i)
        login(request,u)

        response=request.POST   # order_id, signature, razorpay payment_id
        print(response)

        # to change the ordered status to true
        # first retrieve the order object whose order_id matches ith response order id
        id=response['razorpay_order_id']
        o=Order.objects.get(order_id=id)
        o.is_ordered=True
        o.save()

        # to reduce the stock
        items=Order_items.objects.filter(order=o)
        print(items)
        for i in items:
            i.product.stock-=i.quantity
            i.product.save()

        # to delete cart after checkout and successfull payment
        c=Cart.objects.filter(user=u)
        c.delete()

        return render(request,'paymentsuccess.html')



class OrderSummary(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}
        return render(request,'ordersummary.html')