from fastapi import FastAPI
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List

app = FastAPI()

# --- Unified Product Data ---
products = [
    {"id": 1, "name": "Laptop", "price": 55000, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Notebook", "price": 50, "category": "Stationery", "in_stock": True},
    {"id": 3, "name": "Pen", "price": 10, "category": "Stationery", "in_stock": True},
    {"id": 4, "name": "Mouse", "price": 500, "category": "Electronics", "in_stock": True},
    {"id": 5, "name": "Laptop Stand", "price": 1299, "category": "Electronics", "in_stock": True},
    {"id": 6, "name": "Mechanical Keyboard", "price": 2499, "category": "Electronics", "in_stock": True},
    {"id": 7, "name": "Webcam", "price": 1899, "category": "Electronics", "in_stock": False},
]

feedback = []
orders = []
order_counter = 0

# --- Basic Store Endpoints ---
@app.get("/")
def home():
    return {"message": "FastAPI running"}

@app.get("/products")
def get_products():
    return {"products": products, "total": len(products)}

@app.get("/products/category/{category_name}")
def get_by_category(category_name: str):
    result = [p for p in products if p["category"].lower() == category_name.lower()]
    if not result:
        return {"error": "No products found in this category"}
    return {"category": category_name, "products": result, "total": len(result)}

@app.get("/products/instock")
def get_instock():
    available = [p for p in products if p["in_stock"]]
    return {"in_stock_products": available, "count": len(available)}

@app.get("/store/summary")
def store_summary():
    in_stock_count = len([p for p in products if p["in_stock"]])
    out_stock_count = len(products) - in_stock_count
    categories = list(set([p["category"] for p in products]))
    return {
        "store_name": "My E-commerce Store",
        "total_products": len(products),
        "in_stock": in_stock_count,
        "out_of_stock": out_stock_count,
        "categories": categories
    }

@app.get("/products/search/{keyword}")
def search_products(keyword: str):
    results = [p for p in products if keyword.lower() in p["name"].lower()]
    if not results:
        return {"message": "No products matched your search"}
    return {"keyword": keyword, "results": results, "total_matches": len(results)}

@app.get("/products/deals")
def get_deals():
    cheapest = min(products, key=lambda p: p["price"])
    expensive = max(products, key=lambda p: p["price"])
    return {"best_deal": cheapest, "premium_pick": expensive}

# --- Assignment Tasks ---
@app.get("/products/filter")
def filter_products(category: Optional[str] = None,
                    min_price: Optional[int] = None,
                    max_price: Optional[int] = None):
    result = products
    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    return result

@app.get("/products/{product_id}/price")
def get_product_price(product_id: int):
    for p in products:
        if p["id"] == product_id:
            return {"name": p["name"], "price": p["price"]}
    return {"error": "Product not found"}

class CustomerFeedback(BaseModel):
    customer_name: str = Field(..., min_length=2)
    product_id: int = Field(..., gt=0)
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=300)

@app.post("/feedback")
def submit_feedback(fb: CustomerFeedback):
    feedback.append(fb.dict())
    return {
        "message": "Feedback submitted successfully",
        "feedback": fb.dict(),
        "total_feedback": len(feedback)
    }

@app.get("/products/summary")
def product_summary():
    total = len(products)
    in_stock = sum(1 for p in products if p["in_stock"])
    out_stock = total - in_stock
    cheapest = min(products, key=lambda p: p["price"])
    expensive = max(products, key=lambda p: p["price"])
    categories = list({p["category"] for p in products})
    return {
        "total_products": total,
        "in_stock_count": in_stock,
        "out_of_stock_count": out_stock,
        "most_expensive": {"name": expensive["name"], "price": expensive["price"]},
        "cheapest": {"name": cheapest["name"], "price": cheapest["price"]},
        "categories": categories
    }

class OrderItem(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=1, le=50)

class BulkOrder(BaseModel):
    company_name: str = Field(..., min_length=2)
    contact_email: EmailStr
    items: List[OrderItem] = Field(..., min_items=1)

@app.post("/orders/bulk")
def bulk_order(order: BulkOrder):
    confirmed = []
    failed = []
    grand_total = 0
    for item in order.items:
        product = next((p for p in products if p["id"] == item.product_id), None)
        if not product:
            failed.append({"product_id": item.product_id, "reason": "Product not found"})
            continue
        if not product["in_stock"]:
            failed.append({"product_id": item.product_id, "reason": f"{product['name']} is out of stock"})
            continue
        subtotal = product["price"] * item.quantity
        confirmed.append({"product": product["name"], "qty": item.quantity, "subtotal": subtotal})
        grand_total += subtotal
    return {"company": order.company_name, "confirmed": confirmed, "failed": failed, "grand_total": grand_total}

class SimpleOrder(BaseModel):
    product_id: int
    quantity: int

@app.post("/orders")
def place_order(order: SimpleOrder):
    global order_counter
    product = next((p for p in products if p["id"] == order.product_id), None)
    if not product:
        return {"error": "Product not found"}
    order_counter += 1
    new_order = {
        "id": order_counter,
        "product": product["name"],
        "quantity": order.quantity,
        "status": "pending"
    }
    orders.append(new_order)
    return new_order

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return {"error": "Order not found"}
    return order

@app.patch("/orders/{order_id}/confirm")
def confirm_order(order_id: int):
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return {"error": "Order not found"}
    order["status"] = "confirmed"
    return order
from fastapi import FastAPI, HTTPException

app = FastAPI()

# Initial product list
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Notebook", "price": 99, "category": "Stationery", "in_stock": True},
    {"id": 3, "name": "USB Hub", "price": 799, "category": "Electronics", "in_stock": False},
    {"id": 4, "name": "Pen Set", "price": 49, "category": "Stationery", "in_stock": True},
]

# Utility to generate next ID
def next_id():
    return max([p["id"] for p in products], default=0) + 1

# -------------------
# POST /products
# -------------------
@app.post("/products")
def add_product(product: dict):
    # Duplicate check
    for p in products:
        if p["name"].lower() == product["name"].lower():
            raise HTTPException(status_code=400, detail="Duplicate product name")
    new_product = {
        "id": next_id(),
        "name": product["name"],
        "price": product["price"],
        "category": product["category"],
        "in_stock": product["in_stock"]
    }
    products.append(new_product)
    return {"message": "Product added", "product": new_product}

# -------------------
# GET /products/audit (must be above /products/{product_id})
# -------------------
@app.get("/products/audit")
def audit_products():
    total_products = len(products)
    in_stock_items = [p for p in products if p["in_stock"]]
    out_of_stock_items = [p for p in products if not p["in_stock"]]

    in_stock_count = len(in_stock_items)
    out_of_stock_names = [p["name"] for p in out_of_stock_items]
    total_stock_value = sum(p["price"] * 10 for p in in_stock_items)
    most_expensive = max(products, key=lambda p: p["price"])

    return {
        "total_products": total_products,
        "in_stock_count": in_stock_count,
        "out_of_stock_names": out_of_stock_names,
        "total_stock_value": total_stock_value,
        "most_expensive": {
            "name": most_expensive["name"],
            "price": most_expensive["price"]
        }
    }

# -------------------
# GET /products
# -------------------
@app.get("/products")
def list_products():
    return {"products": products, "total": len(products)}

# -------------------
# GET /products/{product_id}
# -------------------
@app.get("/products/{product_id}")
def get_product(product_id: int):
    for p in products:
        if p["id"] == product_id:
            return p
    raise HTTPException(status_code=404, detail="Product not found")

# -------------------
# PUT /products/{product_id}
# -------------------
@app.put("/products/{product_id}")
def update_product(product_id: int, price: int = None, in_stock: bool = None):
    for p in products:
        if p["id"] == product_id:
            if price is not None:
                p["price"] = price
            if in_stock is not None:
                p["in_stock"] = in_stock
            return {"message": "Product updated", "product": p}
    raise HTTPException(status_code=404, detail="Product not found")

# -------------------
# DELETE /products/{product_id}
# -------------------
@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    for p in products:
        if p["id"] == product_id:
            products.remove(p)
            return {"message": f"Product '{p['name']}' deleted"}
    raise HTTPException(status_code=404, detail="Product not found")
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI()

# --- Mock Product Catalog ---
PRODUCTS = {
    1: {"name": "Wireless Mouse", "price": 499, "stock": 10},
    2: {"name": "Notebook", "price": 99, "stock": 50},
    3: {"name": "USB Hub", "price": 299, "stock": 0},  # out of stock
    4: {"name": "Pen Set", "price": 49, "stock": 100},
}

# --- In-memory Cart & Orders ---
cart: Dict[int, Dict] = {}
orders: List[Dict] = []
order_id_counter = 1


class CheckoutRequest(BaseModel):
    customer_name: str
    delivery_address: str


@app.post("/cart/add")
def add_to_cart(product_id: int, quantity: int):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")
    product = PRODUCTS[product_id]
    if product["stock"] <= 0:
        raise HTTPException(status_code=400, detail=f"{product['name']} is out of stock")

    if product_id in cart:
        cart[product_id]["quantity"] += quantity
        cart[product_id]["subtotal"] = cart[product_id]["quantity"] * product["price"]
        return {
            "message": "Cart updated",
            "cart_item": cart[product_id]
        }
    else:
        cart[product_id] = {
            "product_id": product_id,
            "product_name": product["name"],
            "quantity": quantity,
            "unit_price": product["price"],
            "subtotal": product["price"] * quantity
        }
        return {
            "message": "Added to cart",
            "cart_item": cart[product_id]
        }


@app.get("/cart")
def view_cart():
    items = list(cart.values())
    grand_total = sum(item["subtotal"] for item in items)
    return {
        "items": items,
        "item_count": len(items),
        "grand_total": grand_total if items else 0,
        "message": "Cart is empty" if not items else None
    }


@app.delete("/cart/{product_id}")
def remove_item(product_id: int):
    if product_id in cart:
        removed = cart.pop(product_id)
        return {"message": f"{removed['product_name']} removed from cart"}
    raise HTTPException(status_code=404, detail="Item not in cart")


@app.post("/cart/checkout")
def checkout(req: CheckoutRequest):
    global order_id_counter
    if not cart:
        raise HTTPException(status_code=400, detail="Cart is empty")

    placed_orders = []
    grand_total = 0
    for item in list(cart.values()):
        order = {
            "order_id": order_id_counter,
            "customer_name": req.customer_name,
            "delivery_address": req.delivery_address,
            "product": item["product_name"],
            "quantity": item["quantity"],
            "subtotal": item["subtotal"]
        }
        orders.append(order)
        placed_orders.append(order)
        grand_total += item["subtotal"]
        order_id_counter += 1

    cart.clear()
    return {"orders_placed": placed_orders, "grand_total": grand_total}


@app.get("/orders")
def get_orders():
    return {"orders": orders, "total_orders": len(orders)}
from fastapi import FastAPI, Query
from typing import List

app = FastAPI()

# ------------------ SAMPLE DATA ------------------

products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "category": "Electronics"},
    {"id": 2, "name": "Notebook", "price": 99, "category": "Stationery"},
    {"id": 3, "name": "USB Hub", "price": 799, "category": "Electronics"},
    {"id": 4, "name": "Pen Set", "price": 49, "category": "Stationery"},
]

orders = []

# ------------------ 1. SEARCH PRODUCTS ------------------

@app.get("/products/search")
def search_products(keyword: str):
    result = [
        p for p in products
        if keyword.lower() in p["name"].lower()
    ]

    if not result:
        return {"message": f"No products found for: {keyword}"}

    return {
        "keyword": keyword,
        "total_found": len(result),
        "products": result
    }

# ------------------ 2. SORT PRODUCTS ------------------

@app.get("/products/sort")
def sort_products(
    sort_by: str = "price",
    order: str = "asc"
):
    if sort_by not in ["price", "name"]:
        return {"error": "sort_by must be 'price' or 'name'"}

    reverse = True if order == "desc" else False

    sorted_products = sorted(products, key=lambda x: x[sort_by], reverse=reverse)

    return {
        "sort_by": sort_by,
        "order": order,
        "products": sorted_products
    }
@app.get("/products/sort")
def sort_products(
    sort_by: str = "price",
    order: str = "asc"
):
    
    # ⚠️ Validate sort_by
    if sort_by not in ["price", "name"]:
        return {"error": "sort_by must be 'price' or 'name'"}

    # 🔄 Determine order
    reverse = True if order == "desc" else False

    # 🔤 Sorting logic
    sorted_products = sorted(
        products,
        key=lambda p: p[sort_by],
        reverse=reverse
    )

    return {
        "sort_by": sort_by,
        "order": order,
        "products": sorted_products
    }

# ------------------ 3. PAGINATION ------------------

@app.get("/products/page")
def paginate_products(page: int = 1, limit: int = 2):
    start = (page - 1) * limit
    end = start + limit

    total_products = len(products)
    total_pages = (total_products + limit - 1) // limit

    return {
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "products": products[start:end]
    }

# ------------------ 4. CREATE ORDER ------------------

@app.post("/orders")
def create_order(order: dict):
    order_id = len(orders) + 1
    order["order_id"] = order_id
    orders.append(order)
    return {"message": "Order created", "order": order}



# ------------------ 4. SEARCH ORDERS ------------------

@app.get("/orders/search")
def search_orders(customer_name: str):
    result = [
        o for o in orders
        if customer_name.lower() in o["customer_name"].lower()
    ]

    if not result:
        return {"message": f"No orders found for: {customer_name}"}

    return {
        "customer_name": customer_name,
        "total_found": len(result),
        "orders": result
    }
# Assign the data to a variable
customer_data = {
    "customer_name": "rahul",
    "total_found": 2,
    "orders": [
        {"order_id": 1, "customer_name": "Rahul Sharma", "price": 100}, 
        {"order_id": 3, "customer_name": "Rahul Kumar", "price": 50}
    ]
}

# ------------------ 5. SORT BY CATEGORY THEN PRICE ------------------

@app.get("/products/sort-by-category")
def sort_by_category():
    sorted_products = sorted(products, key=lambda x: (x["category"], x["price"]))

    return {
        "products": sorted_products
    }

# ------------------ 6. COMBINED ENDPOINT ------------------

@app.get("/products/browse")
def browse_products(
    keyword: str = None,
    sort_by: str = "price",
    order: str = "asc",
    page: int = 1,
    limit: int = 4
):
    result = products

    # 🔍 FILTER
    if keyword:
        result = [
            p for p in result
            if keyword.lower() in p["name"].lower()
        ]

    # 🔤 SORT
    reverse = True if order == "desc" else False
    if sort_by in ["price", "name"]:
        result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)

    # 📄 PAGINATE
    total_found = len(result)
    total_pages = (total_found + limit - 1) // limit

    start = (page - 1) * limit
    end = start + limit
    paginated = result[start:end]

    return {
        "keyword": keyword,
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "limit": limit,
        "total_found": total_found,
        "total_pages": total_pages,
        "products": paginated
    }