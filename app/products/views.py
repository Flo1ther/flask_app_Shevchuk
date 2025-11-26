from flask import render_template, request, redirect, url_for, flash
from . import products_bp
from .models import Product, Category
from app.models import db


@products_bp.route('/')
def products():
    """Display all active products"""
    all_products = Product.query.filter_by(active=True).order_by(Product.name).all()
    return render_template('products/products.html', products=all_products)


@products_bp.route('/create', methods=['GET', 'POST'])
def create_product():
    """Create a new product"""
    from app.forms import ProductForm
    form = ProductForm()

    # Populate category choices
    categories = Category.query.order_by(Category.name).all()
    form.category_id.choices = [(0, '-- No Category --')] + [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        category_id = form.category_id.data if form.category_id.data != 0 else None

        new_product = Product(
            name=form.name.data,
            price=form.price.data,
            active=form.active.data,
            category_id=category_id
        )

        db.session.add(new_product)
        db.session.commit()

        flash('Product added successfully!', 'success')
        return redirect(url_for('products.products'))

    return render_template('products/add_product.html', form=form, title='Create Product')


@products_bp.route('/<int:id>')
def detail_product(id):
    """View specific product details"""
    product = Product.query.get_or_404(id)
    return render_template('products/detail_product.html', product=product)


@products_bp.route('/<int:id>/update', methods=['GET', 'POST'])
def update_product(id):
    """Edit product"""
    from app.forms import ProductForm
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)

    # Populate category choices
    categories = Category.query.order_by(Category.name).all()
    form.category_id.choices = [(0, '-- No Category --')] + [(c.id, c.name) for c in categories]

    if request.method == 'GET':
        # Set the current category or 0 if None
        form.category_id.data = product.category_id if product.category_id else 0

    if form.validate_on_submit():
        product.name = form.name.data
        product.price = form.price.data
        product.active = form.active.data
        product.category_id = form.category_id.data if form.category_id.data != 0 else None

        db.session.commit()

        flash('Product updated successfully!', 'success')
        return redirect(url_for('products.detail_product', id=product.id))

    return render_template('products/add_product.html', form=form, title='Edit Product', product=product)


@products_bp.route('/<int:id>/delete', methods=['GET', 'POST'])
def delete_product(id):
    """Delete product"""
    product = Product.query.get_or_404(id)

    if request.method == 'POST':
        db.session.delete(product)
        db.session.commit()

        flash('Product deleted successfully!', 'success')
        return redirect(url_for('products.products'))

    # GET request - show confirmation page
    return render_template('products/delete_confirm.html', product=product)