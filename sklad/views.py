from .models import Product, StockMovement, Membership,Organization,ProductVariant
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.db import transaction


def get_user_organization(user):
    membership = Membership.objects.filter(
        user=user
    ).select_related("organization").first()

    if not membership:
        return None

    return membership.organization



@login_required
def warehouse(request):
    organization = get_user_organization(request.user)

    if not organization:
        messages.error(request, "Вы не состоите ни в одной компании!")
        return redirect("login")

    products = Product.objects.filter(
    organization=organization
)

    return render(
        request,
        "sklad/warehouse.html",
        {"products": products}
    )


@login_required
def add_stock(request, variant_id):
    organization = get_user_organization(request.user)

    variant = get_object_or_404(
        ProductVariant,
        id=variant_id,
        product__organization=organization
    )

    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity"))

            if quantity <= 0:
                messages.error(request, "Количество должно быть больше нуля!")
                return redirect("warehouse")

            StockMovement.objects.create(
                variant=variant,
                movement_type="in",
                quantity=quantity
            )

            messages.success(
                request,
                f"Добавлено {quantity} шт. товара!"
            )

        except (ValueError, TypeError):
            messages.error(request, "Введите корректное количество!")

    return redirect("warehouse")

@login_required
def sell_stock(request, variant_id):
    organization = get_user_organization(request.user)

    variant = get_object_or_404(
        ProductVariant,
        id=variant_id,
        product__organization=organization
    )

    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity"))

            if quantity <= 0:
                messages.error(request, "Количество должно быть больше нуля!")
                return redirect("warehouse")

            if quantity > variant.stock_balance:
                messages.error(
                    request,
                    "Недостаточно товара на складе!"
                )
                return redirect("warehouse")

            StockMovement.objects.create(
                variant=variant,
                movement_type="out",
                quantity=quantity
            )

            messages.success(
                request,
                f"Продано {quantity} шт. товара!"
            )

        except (ValueError, TypeError):
            messages.error(request, "Введите корректное количество!")

    return redirect("warehouse")


@login_required
def add_product(request):
    organization = get_user_organization(request.user)

    if not organization:
        messages.error(request, "Вы не состоите ни в одной компании!")
        return redirect("login")

    if request.method == "POST":
        name = request.POST.get("name")
        units_per_pack = request.POST.get("units_per_pack")

        product = Product.objects.create(
            organization=organization,
            name=name,
            units_per_pack=units_per_pack
        )

        ProductVariant.objects.create(
            product=product,
            size="",
            color=""
        )

        messages.success(request, "Товар успешно создан!")
        return redirect("warehouse")

    return render(request, "sklad/add_product.html")

@login_required
def add_variant(request, product_id):
    organization = get_user_organization(request.user)

    product = get_object_or_404(
        Product,
        id=product_id,
        organization=organization
    )
    if request.method == "POST":
        size = request.POST.get("size", "").strip()
        color = request.POST.get("color", "").strip()

        if not size and not color:
            messages.error(request, "Укажи размер или цвет!")
            return redirect("warehouse")

        ProductVariant.objects.create(
            product=product,
            size=size,
            color=color
        )

        messages.success(request, "Вариант товара успешно добавлен!")
        return redirect("warehouse")

    return render(
        request,
        "sklad/add_variant.html",
        {"product": product}
    )


@login_required
def product_history(request, product_id):
    organization = get_user_organization(request.user)

    product = get_object_or_404(
        Product,
        id=product_id,
        organization=organization
    )

    movements = StockMovement.objects.filter(
        variant__product=product
    ).select_related(
        "variant"
    ).order_by(
        "-created_at", "-id"
    )

    return render(
        request,
        "sklad/product_history.html",
        {
            "product": product,
            "movements": movements
        }
    )

def register(request):
    if request.user.is_authenticated:
        return redirect("warehouse")
    
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        organization_name = request.POST.get("organization_name")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Такой логин уже занят!")
            return redirect("register")

        if not username or not password or not organization_name:
            messages.error(request, "Заполните все поля!")
            return redirect("register")

        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                password=password
            )

            organization = Organization.objects.create(
                name=organization_name
            )

            Membership.objects.create(
                user=user,
                organization=organization,
                role="owner"
            )

        login(request, user)

        return redirect("warehouse")

    return render(request, "sklad/register.html")


@login_required
def edit_product(request, product_id):
    organization = get_user_organization(request.user)

    product = get_object_or_404(
        Product,
        id=product_id,
        organization=organization
    )

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        units_per_pack = request.POST.get("units_per_pack")

        if not name:
            messages.error(request, "Введите название товара!")
            return redirect("edit_product", product_id=product.id)

        product.name = name
        product.units_per_pack = units_per_pack
        product.save()

        messages.success(request, "Товар успешно изменён!")
        return redirect("warehouse")

    return render(
        request,
        "sklad/edit_product.html",
        {"product": product}
    )

@login_required
def edit_variant(request, variant_id):
    organization = get_user_organization(request.user)

    variant = get_object_or_404(
        ProductVariant,
        id=variant_id,
        product__organization=organization
    )

    if variant.movements.exists():
        messages.error(
            request,
            "Нельзя изменять вариант, по которому уже были складские операции. Создайте новый вариант!"
        )
        return redirect("warehouse")

    if request.method == "POST":
        size = request.POST.get("size", "").strip()
        color = request.POST.get("color", "").strip()

        if not size and not color:
            messages.error(request, "Укажи размер или цвет!")
            return redirect("edit_variant", variant_id=variant.id)

        variant.size = size
        variant.color = color
        variant.save()

        messages.success(request, "Вариант товара успешно изменён!")
        return redirect("warehouse")

    return render(
        request,
        "sklad/edit_variant.html",
        {"variant": variant}
    )


@login_required
def delete_variant(request, variant_id):
    organization = get_user_organization(request.user)

    variant = get_object_or_404(
        ProductVariant,
        id=variant_id,
        product__organization=organization
    )

    if request.method == "POST":

        if variant.movements.exists():
            messages.error(
                request,
                "Нельзя удалить вариант, по которому уже были складские операции!"
            )
            return redirect("warehouse")

        variant.delete()

        messages.success(
            request,
            "Вариант товара успешно удалён!"
        )

    return redirect("warehouse")
