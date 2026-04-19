import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function OrderHistoryPage() {
  const { user } = useAuth();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadHistory = async () => {
      if (!user?.user_id) return;
      setLoading(true);
      setError("");
      try {
        const response = await api.get(`/orders/${user.user_id}`);
        setOrders(response.data.data || []);
      } catch (requestError) {
        setError(requestError.response?.data?.message || "Could not load order history");
      } finally {
        setLoading(false);
      }
    };

    loadHistory();
  }, [user?.user_id]);

  if (loading) return <div className="page"><p className="muted">Loading your orders...</p></div>;

  return (
    <div className="page">
      <section className="panel">
        <div className="section-head">
          <h2>Order History</h2>
          <p className="muted">Track all your previous and ongoing orders.</p>
        </div>

        {error && <p className="error">{error}</p>}
        {!orders.length && !error && <p className="muted">No orders yet. Start from menu.</p>}

        <div className="history-grid">
          {orders.map((order) => (
            <article key={order.order_id} className="order-card">
              <div className="between">
                <h3>Order #{order.order_id}</h3>
                <span className="status-pill">{order.order_status}</span>
              </div>
              <p className="muted">Restaurant: {order.restaurant_name || "N/A"}</p>
              <p className="muted">Date: {order.order_date ? new Date(order.order_date).toLocaleString() : "-"}</p>
              <p><strong>Amount:</strong> Rs. {Number(order.total_amount || 0).toFixed(2)}</p>

              <div className="summary-list">
                {(order.items || []).slice(0, 3).map((item) => (
                  <div key={`${order.order_id}-${item.food_item_id || item.food_id}`} className="between">
                    <span>{item.item_name} x {item.quantity}</span>
                    <span>Rs. {Number(item.subtotal).toFixed(2)}</span>
                  </div>
                ))}
              </div>

              <div className="history-actions">
                <Link to={`/summary/${order.order_id}`} className="ghost-link">View Summary</Link>
                {order.order_status !== "CONFIRMED" && (
                  <Link to={`/payment/${order.order_id}`} className="ghost-link">
                    Pay Now
                  </Link>
                )}
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
