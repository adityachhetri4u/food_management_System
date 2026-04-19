import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function OrderSummaryPage() {
  const { orderId } = useParams();
  const { user } = useAuth();
  const [order, setOrder] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const isConfirmed = useMemo(() => order?.order_status === "CONFIRMED", [order]);

  useEffect(() => {
    const loadOrder = async () => {
      if (!user?.user_id) return;
      setLoading(true);
      setError("");
      try {
        const response = await api.get(`/orders/${user.user_id}`);
        const foundOrder = (response.data.data || []).find((item) => String(item.order_id) === String(orderId));
        setOrder(foundOrder || null);
      } catch (requestError) {
        setError(requestError.response?.data?.message || "Could not fetch order summary");
      } finally {
        setLoading(false);
      }
    };

    loadOrder();
  }, [orderId, user?.user_id]);

  if (loading) return <div className="page"><p className="muted">Loading order summary...</p></div>;
  if (!order) return <div className="page"><p className="error">Order not found.</p></div>;

  return (
    <div className="page">
      <section className="panel">
        <h2>Order Summary #{order.order_id}</h2>
        <p className="muted">Restaurant: {order.restaurant_name}</p>
        <p className="muted">Current Status: {order.order_status}</p>
        <p className="muted">Payment: {order.payment_status || "PENDING"}</p>

        <div className="summary-list">
          {order.items?.map((item) => (
            <div key={`${item.order_id}-${item.food_item_id}`} className="between">
              <span>
                {item.item_name} x {item.quantity}
              </span>
              <span>Rs. {Number(item.subtotal).toFixed(2)}</span>
            </div>
          ))}
        </div>

        <div className="between">
          <strong>Total Amount</strong>
          <strong>Rs. {Number(order.total_amount).toFixed(2)}</strong>
        </div>

        {!isConfirmed && (
          <div className="history-actions">
            <Link to={`/payment/${order.order_id}`} className="ghost-link">Go To Payment</Link>
          </div>
        )}

        {isConfirmed && <p className="success">Payment complete. Your order is confirmed.</p>}
        {error && <p className="error">{error}</p>}
      </section>
    </div>
  );
}
