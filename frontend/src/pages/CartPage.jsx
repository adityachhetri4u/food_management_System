import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { useCart } from "../context/CartContext";

export default function CartPage() {
  const { items, updateQuantity, totalAmount, clearCart } = useCart();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [placingOrder, setPlacingOrder] = useState(false);

  const singleRestaurantId = useMemo(() => {
    if (!items.length) return null;
    const unique = [...new Set(items.map((item) => item.restaurant_id))];
    return unique.length === 1 ? unique[0] : null;
  }, [items]);

  const handlePlaceOrder = async () => {
    if (!items.length) return;
    if (!singleRestaurantId) {
      setError("Please keep cart items from only one restaurant per order.");
      return;
    }

    setError("");
    setPlacingOrder(true);

    try {
      const payload = {
        restaurant_id: singleRestaurantId,
        items: items.map((item) => ({
          food_item_id: item.food_item_id,
          quantity: item.quantity,
        })),
      };

      const response = await api.post("/orders", payload);
      const orderId = response.data.data.order_id;
      clearCart();
      navigate(`/summary/${orderId}`);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Unable to place order");
    } finally {
      setPlacingOrder(false);
    }
  };

  return (
    <div className="page">
      <section className="panel">
        <div className="section-head">
          <h2>Your Cart</h2>
          <p className="muted">Review items before placing your order.</p>
        </div>
        {!items.length && <p className="muted">Your cart is empty.</p>}
        {items.map((item) => (
          <div key={item.food_item_id} className="cart-row">
            <div>
              <h3>{item.item_name}</h3>
              <p className="muted">Rs. {Number(item.price).toFixed(2)}</p>
            </div>
            <div className="qty-wrap">
              <button type="button" onClick={() => updateQuantity(item.food_item_id, item.quantity - 1)}>
                -
              </button>
              <span>{item.quantity}</span>
              <button type="button" onClick={() => updateQuantity(item.food_item_id, item.quantity + 1)}>
                +
              </button>
            </div>
          </div>
        ))}

        <hr />
        <div className="between">
          <strong>Total</strong>
          <strong>Rs. {totalAmount.toFixed(2)}</strong>
        </div>

        {error && <p className="error">{error}</p>}

        <button type="button" onClick={handlePlaceOrder} disabled={!items.length || placingOrder}>
          {placingOrder ? "Placing order..." : "Place Order"}
        </button>
        <p className="auth-switch">Want to add more items? <Link to="/menu">Continue shopping</Link></p>
      </section>
    </div>
  );
}
