from flask import render_template, request
from . import products_bp

@products_bp.route("/<name>")
def information(name):
    age = request.args.get("age")
    in_stock = request.args.get("in_stock")
    if in_stock is not None:
        in_stock = in_stock.lower() in ('true', '1', 'yes')
    price = request.args.get("price")
    image = request.args.get("image")

    return render_template("products/product.html", name=name, age=age, in_stock=in_stock, price=price, image=image)