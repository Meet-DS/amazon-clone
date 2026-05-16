document.addEventListener("DOMContentLoaded", function() {
    const addProductBtn = document.getElementById("addProductBtn");
    const viewOrdersBtn = document.getElementById("viewOrdersBtn");

    addProductBtn.addEventListener("click", () => {
        alert("Redirecting to Add Product Page...");
        window.location.href = "/seller/add-product/";
    });

    viewOrdersBtn.addEventListener("click", () => {
        alert("Redirecting to Orders Page...");
        window.location.href = "/seller/orders/";
    });
});
