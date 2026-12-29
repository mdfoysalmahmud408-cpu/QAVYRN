
let cart = [];

// Add product to cart
function addToCart(id, name, price) {
    const existingItem = cart.find(item => item.id === id);

    if (existingItem) {
        existingItem.quantity++;
    } else {
        cart.push({
            id: id,
            name: name,
            price: price,
            quantity: 1
        });
    }

    updateCart();
    alert(name + " added to cart!");
}

// Update cart
function updateCart() {
    const cartItems = document.getElementById("cart-items");
    const totalElement = document.getElementById("total");
    const cartCount = document.getElementById("cart-count");

    cartItems.innerHTML = "";

    let total = 0;
    let count = 0;

    cart.forEach(item => {
        const itemTotal = item.price * item.quantity;

        total += itemTotal;
        count += item.quantity;

        cartItems.innerHTML += `
            <div class="cart-item">
                <span>${item.name} × ${item.quantity}</span>
                <span>৳${itemTotal}</span>
                <button onclick="removeItem(${item.id})">
                    Remove
                </button>
            </div>
        `;
    });

    totalElement.textContent = total;
    cartCount.textContent = count;
}

// Remove product
function removeItem(id) {
    cart = cart.filter(item => item.id !== id);
    updateCart();
}

// Open cart
function showCart() {
    document.getElementById("cart-box").style.display = "block";
}

// Close cart
function closeCart() {
    document.getElementById("cart-box").style.display = "none";
}

// Show checkout form
function checkout() {
    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    document.getElementById("checkout-form").style.display = "block";
}

// Place order
async function placeOrder(event) {
    event.preventDefault();

    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    const name = document.getElementById("customer-name").value.trim();
    const phone = document.getElementById("customer-phone").value.trim();
    const address = document.getElementById("customer-address").value.trim();
    const payment = document.getElementById("payment-method").value;

    const orderData = {
        name: name,
        phone: phone,
        address: address,
        payment: payment,
        cart: cart
    };

    try {
        const response = await fetch("/place-order", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(orderData)
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            alert(result.message || "Order failed!");
            return;
        }

        alert(
            "ORDER SUCCESSFUL!\n\n" +
            "Order ID: " + result.order_id + "\n" +
            "Customer: " + name + "\n" +
            "Total: ৳" + result.total + "\n\n" +
            "Thank you for shopping with QAVYRN!"
        );

        cart = [];
        updateCart();

        document.querySelector("#checkout-form form").reset();
        document.getElementById("checkout-form").style.display = "none";

        closeCart();

    } catch (error) {
        alert("Something went wrong. Please try again.");
        console.error(error);
    }
}

// Initial cart update
updateCart();


// Filter products by category
function filterProducts(category, clickedButton) {
    const productCards = document.querySelectorAll(".product-card");
    const categoryButtons = document.querySelectorAll(".category-btn");
    const noProductsMessage = document.getElementById("no-products-message");
    let visibleCount = 0;

    productCards.forEach(card => {
        const matches = category === "All" || card.dataset.category === category;
        card.style.display = matches ? "" : "none";
        if (matches) visibleCount++;
    });

    categoryButtons.forEach(button => button.classList.remove("active"));
    if (clickedButton) clickedButton.classList.add("active");

    if (noProductsMessage) {
        noProductsMessage.style.display = visibleCount === 0 ? "block" : "none";
    }
}
