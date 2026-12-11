from django.shortcuts import render,redirect,get_object_or_404
from ProjectApp.models import Product,Details
from .models import Cart,Orders
from django.contrib import messages

# Create your views here.

def addCart(req,id):
        
        product=get_object_or_404(Product,id=id)
        user_id=None
        
        try:
            user_id=req.session['user']
        except:
            return redirect('user:login')
   
        try:
            cartitem=Cart.objects.get(product=product,user_id=user_id)
            if cartitem.quantity<cartitem.product.stock:
                cartitem.quantity +=1
                cartitem.save()
                
            return redirect('cart:display')
                
        except:
            cartitem=Cart(product=product,user_id=user_id,quantity=1)
            cartitem.save()
            return redirect('cart:display')
  
def display(req):
    try:
        user_id = req.session['user']
        # Retrieve all Cart items associated with the user
        cart_items = Cart.objects.filter(user_id=user_id)
        # Calculate total amount
        total_amount = sum(item.product.price * item.quantity for item in cart_items)
        detail=Details.objects.all()
        return render(req, 'cart.html', {"data": cart_items, "total_amount": total_amount,"details":detail})

    except KeyError:
        # If user is not logged in, redirect to login page
        return redirect('user:login')
        
    
       

def Remove(req,id):
    if 'user' not in req.session:
        return redirect('user:login')
    product=get_object_or_404(Product,id=id)
    user_id=req.session["user"]
    cartitem=Cart.objects.filter(product=product,user_id=user_id).first()
    if cartitem and cartitem.quantity>1:
        cartitem.quantity -=1
        cartitem.save()
    return redirect('cart:display')

def Delete(req,id):
     if 'user' not in req.session:
         return redirect('user:login')
     user_id=req.session["user"]
     product=get_object_or_404(Product,id=id)
     Cart.objects.filter(product=product,user_id=user_id).delete()
     return redirect('cart:display')
 
def Buy(req):
    if 'user' not in req.session:
        return redirect('user:login')
    user_id = req.session['user']
    cart_items = Cart.objects.filter(user_id=user_id)
    selected_address = req.POST.get('selected_address')
    
    print(type(selected_address))

    for cart_item in cart_items:
        product = cart_item.product
        quantity_to_purchase = cart_item.quantity

        if product.stock >= quantity_to_purchase:
            product.stock -= quantity_to_purchase
            product.save()
            order = Orders(quantity=cart_item.quantity, product=cart_item.product, address=selected_address)
            order.save()
        else:
            cart_item.delete()

            messages.warning(req, f"Insufficient stock for {product.name}. Item removed from the cart.")

            return redirect('cart:display')
    cart_items.delete()
    return redirect('/')



