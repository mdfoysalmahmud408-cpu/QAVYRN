let cart = [];

window.addToCart = function (id, name, price) {
    try {
        id = Number(id);
        price = Number(price);
        const existingItem = cart.find(item => item.id === id);

        if (existingItem) {
            existingItem.quantity += 1;
        } else {
            cart.push({ id, name: String(name), price, quantity: 1 });
        }

        window.updateCart();
        alert(String(name) + " added to cart!");
    } catch (error) {
        console.error("Add to cart error:", error);
        alert("Could not add this product. Please refresh the page and try again.");
    }
};

window.updateCart = function () {
    const cartItems = document.getElementById("cart-items");
    const totalElement = document.getElementById("total");
    const cartCount = document.getElementById("cart-count");

    if (!cartItems || !totalElement || !cartCount) {
        console.error("Cart elements are missing from the page.");
        return;
    }

    cartItems.innerHTML = "";
    let total = 0;
    let count = 0;

    cart.forEach(item => {
        const itemTotal = item.price * item.quantity;
        total += itemTotal;
        count += item.quantity;

        const row = document.createElement("div");
        row.className = "cart-item";

        const name = document.createElement("span");
        name.textContent = item.name + " × " + item.quantity;

        const amount = document.createElement("span");
        amount.textContent = "৳" + itemTotal;

        const removeButton = document.createElement("button");
        removeButton.type = "button";
        removeButton.textContent = "Remove";
        removeButton.addEventListener("click", () => window.removeItem(item.id));

        row.append(name, amount, removeButton);
        cartItems.appendChild(row);
    });

    totalElement.textContent = total;
    cartCount.textContent = count;
};

window.removeItem = function (id) {
    cart = cart.filter(item => item.id !== Number(id));
    window.updateCart();
};

window.showCart = function () {
    const box = document.getElementById("cart-box");
    if (box) box.style.display = "block";
};

window.closeCart = function () {
    const box = document.getElementById("cart-box");
    if (box) box.style.display = "none";
};

window.checkout = function () {
    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }
    const form = document.getElementById("checkout-form");
    if (form) form.style.display = "block";
};

window.placeOrder = async function (event) {
    event.preventDefault();

    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    const orderData = {
        name: document.getElementById("customer-name").value.trim(),
        phone: document.getElementById("customer-phone").value.trim(),
        address: document.getElementById("customer-address").value.trim(),
        payment: document.getElementById("payment-method").value,
        cart: cart
    };

    try {
        const response = await fetch("/place-order", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(orderData)
        });
        const result = await response.json();

        if (!response.ok || !result.success) {
            alert(result.message || "Order failed!");
            return;
        }

        alert("ORDER SUCCESSFUL!\n\nOrder ID: " + result.order_id +
            "\nCustomer: " + orderData.name +
            "\nTotal: ৳" + result.total +
            "\n\nThank you for shopping with QAVYRN!");

        cart = [];
        window.updateCart();
        document.querySelector("#checkout-form form").reset();
        document.getElementById("checkout-form").style.display = "none";
        window.closeCart();
    } catch (error) {
        console.error("Order error:", error);
        alert("Something went wrong. Please try again.");
    }
};

window.filterProducts = function (category, clickedButton) {
    const productCards = document.querySelectorAll(".product-card");
    const categoryButtons = document.querySelectorAll(".category-btn");
    const noProductsMessage = document.getElementById("no-products-message");
    let visibleCount = 0;

    productCards.forEach(card => {
        const matches = category === "All" || (card.dataset.category || "").trim().toLowerCase() === category.trim().toLowerCase();
        card.hidden = !matches;
        if (matches) visibleCount++;
    });

    categoryButtons.forEach(button => { button.classList.remove("active"); button.setAttribute("aria-pressed", "false"); });
    if (clickedButton) { clickedButton.classList.add("active"); clickedButton.setAttribute("aria-pressed", "true"); }

    if (noProductsMessage) {
        noProductsMessage.style.display = visibleCount === 0 ? "block" : "none";
    }
};

document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".category-btn").forEach(button => {
        button.addEventListener("click", function () {
            window.filterProducts(this.dataset.category, this);
        });
    });
    document.querySelectorAll(".add-to-cart-btn").forEach(button => {
        button.addEventListener("click", function () {
            window.addToCart(
                this.dataset.productId,
                this.dataset.productName,
                this.dataset.productPrice
            );
        });
    });
    window.updateCart();
    const allButton = document.querySelector(".category-btn[data-category=\"All\"]");
    if (allButton) window.filterProducts("All", allButton);
});
