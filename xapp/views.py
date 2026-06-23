# xapp/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_http_methods
from django.db.models import Sum
from .models import ItemMaster, GoodsIn, GoodsOut


# ==================== ITEM MASTER ====================

def item_list(request):
    items = ItemMaster.objects.all()
    return render(request, 'xapp/item_list.html', {'items': items})


def item_detail(request, pk):
    item = get_object_or_404(ItemMaster, pk=pk)
    return render(request, 'xapp/item_detail.html', {'item': item})


@require_http_methods(["GET", "POST"])
def item_create(request):
    if request.method == "POST":
        data = request.POST
        ItemMaster.objects.create(
            item_name=data.get('item_name'),
            description=data.get('description'),
            has_expiry=data.get('has_expiry') == 'on',
            has_entry_number=data.get('has_entry_number') == 'on',
        )
        return redirect('xapp:item_list')
    return render(request, 'xapp/item_form.html')


@require_http_methods(["GET", "POST"])
def item_update(request, pk):
    item = get_object_or_404(ItemMaster, pk=pk)
    if request.method == "POST":
        data = request.POST
        item.item_name = data.get('item_name', item.item_name)
        item.description = data.get('description', item.description)
        item.has_expiry = data.get('has_expiry') == 'on'
        item.has_entry_number = data.get('has_entry_number') == 'on'
        item.save()
        return redirect('xapp:item_list')
    return render(request, 'xapp/item_form.html', {'item': item})


@require_http_methods(["POST"])
def item_delete(request, pk):
    item = get_object_or_404(ItemMaster, pk=pk)
    item.delete()
    return redirect('xapp:item_list')


# ==================== GOODS IN ====================

def goods_in_list(request):
    goods_in = GoodsIn.objects.select_related('item').all().order_by('-date_added')
    return render(request, 'xapp/goods_in_list.html', {'goods_in': goods_in})


def goods_in_detail(request, pk):
    goods_in = get_object_or_404(GoodsIn, pk=pk)
    return render(request, 'xapp/goods_in_detail.html', {'goods_in': goods_in})


@require_http_methods(["GET", "POST"])
def goods_in_create(request):
    items = ItemMaster.objects.all()
    if request.method == "POST":
        data = request.POST
        GoodsIn.objects.create(
            item_id=data.get('item'),
            quantity=data.get('quantity'),
            expiry_date=data.get('expiry_date') or None,
            entry_number=data.get('entry_number') or None,
        )
        return redirect('xapp:goods_in_list')
    return render(request, 'xapp/goods_in_form.html', {'items': items})


@require_http_methods(["GET", "POST"])
def goods_in_update(request, pk):
    goods_in = get_object_or_404(GoodsIn, pk=pk)
    items = ItemMaster.objects.all()
    if request.method == "POST":
        data = request.POST
        goods_in.item_id = data.get('item', goods_in.item_id)
        goods_in.quantity = data.get('quantity', goods_in.quantity)
        goods_in.expiry_date = data.get('expiry_date') or None
        goods_in.entry_number = data.get('entry_number') or None
        goods_in.save()
        return redirect('xapp:goods_in_list')
    return render(request, 'xapp/goods_in_form.html', {'goods_in': goods_in, 'items': items})


@require_http_methods(["POST"])
def goods_in_delete(request, pk):
    goods_in = get_object_or_404(GoodsIn, pk=pk)
    goods_in.delete()
    return redirect('xapp:goods_in_list')


# ==================== PICKING LOGIC ====================

def get_picking_order(item):
    """
    Returns GoodsIn queryset in correct picking order based on item type:
    - has_expiry      → earliest expiry date first (FEFO)
    - has_entry_number → lowest entry number first
    - default          → oldest date_added first (FIFO)
    """
    qs = GoodsIn.objects.filter(item=item, quantity__gt=0)

    if item.has_expiry:
        return qs.order_by('expiry_date')        # FEFO
    elif item.has_entry_number:
        return qs.order_by('entry_number')       # Entry number priority
    else:
        return qs.order_by('date_added')         # FIFO


# ==================== GOODS OUT ====================

def goods_out_list(request):
    goods_out = GoodsOut.objects.select_related('item').all().order_by('-date_removed')
    return render(request, 'xapp/goods_out_list.html', {'goods_out': goods_out})


def goods_out_detail(request, pk):
    goods_out = get_object_or_404(GoodsOut, pk=pk)
    return render(request, 'xapp/goods_out_detail.html', {'goods_out': goods_out})


@require_http_methods(["GET", "POST"])
def goods_out_create(request):
    items = ItemMaster.objects.all()
    error = None

    if request.method == "POST":
        data = request.POST
        item_id = data.get('item')
        quantity_needed = int(data.get('quantity', 0))
        item = get_object_or_404(ItemMaster, pk=item_id)

        # Check available stock
        total_in = GoodsIn.objects.filter(item=item).aggregate(t=Sum('quantity'))['t'] or 0
        total_out = GoodsOut.objects.filter(item=item).aggregate(t=Sum('quantity'))['t'] or 0
        available_stock = total_in - total_out

        if quantity_needed > available_stock:
            error = f"Not enough stock. Available: {available_stock}, Requested: {quantity_needed}"
        else:
            # Apply picking logic
            remaining = quantity_needed
            picking_batches = get_picking_order(item)

            for batch in picking_batches:
                if remaining <= 0:
                    break
                if batch.quantity <= remaining:
                    remaining -= batch.quantity
                    batch.quantity = 0
                else:
                    batch.quantity -= remaining
                    remaining = 0
                batch.save()

            # Record goods out
            GoodsOut.objects.create(
                item=item,
                quantity=quantity_needed,
            )
            return redirect('xapp:goods_out_list')

    return render(request, 'xapp/goods_out_form.html', {'items': items, 'error': error})


@require_http_methods(["GET", "POST"])
def goods_out_update(request, pk):
    goods_out = get_object_or_404(GoodsOut, pk=pk)
    items = ItemMaster.objects.all()
    if request.method == "POST":
        data = request.POST
        goods_out.item_id = data.get('item', goods_out.item_id)
        goods_out.quantity = data.get('quantity', goods_out.quantity)
        goods_out.save()
        return redirect('xapp:goods_out_list')
    return render(request, 'xapp/goods_out_form.html', {'goods_out': goods_out, 'items': items})


@require_http_methods(["POST"])
def goods_out_delete(request, pk):
    goods_out = get_object_or_404(GoodsOut, pk=pk)
    goods_out.delete()
    return redirect('xapp:goods_out_list')


# ==================== STOCK REPORT ====================

def stock_report(request):
    items = ItemMaster.objects.all()
    report = []

    for item in items:
        total_in = GoodsIn.objects.filter(item=item).aggregate(t=Sum('quantity'))['t'] or 0
        total_out = GoodsOut.objects.filter(item=item).aggregate(t=Sum('quantity'))['t'] or 0
        current_stock = total_in - total_out
        picking_batches = get_picking_order(item)

        report.append({
            'item': item,
            'total_in': total_in,
            'total_out': total_out,
            'current_stock': current_stock,
            'next_batch': picking_batches.first(),  # shows what will be picked next
        })

    return render(request, 'xapp/stock_report.html', {'report': report})


# ==================== SYNTHETIC DATA ====================

def load_synthetic_data(request):
    """
    Visit /xapp/load-test-data/ once to populate 100 Goods In
    and 100 Goods Out records for testing Stock Report.
    """
    import random
    from datetime import date, timedelta

    # Create 5 test items if not exist
    item_configs = [
        {'item_name': 'Paracetamol 500mg', 'description': 'Pain relief tablet', 'has_expiry': True,  'has_entry_number': False},
        {'item_name': 'Amoxicillin 250mg', 'description': 'Antibiotic capsule',  'has_expiry': True,  'has_entry_number': True},
        {'item_name': 'Surgical Gloves',   'description': 'Latex free gloves',   'has_expiry': False, 'has_entry_number': True},
        {'item_name': 'IV Saline 500ml',   'description': 'IV fluid bag',        'has_expiry': True,  'has_entry_number': False},
        {'item_name': 'Cotton Bandage',    'description': 'Sterile bandage roll', 'has_expiry': False, 'has_entry_number': False},
    ]

    items = []
    for config in item_configs:
        obj, _ = ItemMaster.objects.get_or_create(item_name=config['item_name'], defaults=config)
        items.append(obj)

    # Create 100 Goods In records
    goods_in_created = 0
    for i in range(100):
        item = random.choice(items)
        expiry = None
        entry_num = None
        if item.has_expiry:
            expiry = date.today() + timedelta(days=random.randint(30, 730))
        if item.has_entry_number:
            entry_num = random.randint(1000, 9999)
        GoodsIn.objects.create(
            item=item,
            quantity=random.randint(10, 200),
            expiry_date=expiry,
            entry_number=entry_num,
        )
        goods_in_created += 1

    # Create 100 Goods Out records
    goods_out_created = 0
    for i in range(100):
        item = random.choice(items)
        total_in = GoodsIn.objects.filter(item=item).aggregate(t=Sum('quantity'))['t'] or 0
        total_out = GoodsOut.objects.filter(item=item).aggregate(t=Sum('quantity'))['t'] or 0
        available = total_in - total_out
        if available > 0:
            qty = random.randint(1, min(available, 50))
            GoodsOut.objects.create(item=item, quantity=qty)
            goods_out_created += 1

    return render(request, 'xapp/synthetic_done.html', {
        'goods_in_created': goods_in_created,
        'goods_out_created': goods_out_created,
    })