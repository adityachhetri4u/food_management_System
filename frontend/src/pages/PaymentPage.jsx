import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function PaymentPage() {
  const { orderId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [order, setOrder] = useState(null);
  const [paymentMode, setPaymentMode] = useState("CARD");
  const [loading, setLoading] = useState(true);
  const [paying, setPaying] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadOrder = async () => {
      if (!user?.user_id) return;
      setLoading(true);
      setError("");
      try {
        const response = await api.get(`/orders/${user.user_id}`);
        const target = (response.data.data || []).find((item) => String(item.order_id) === String(orderId));
        setOrder(target || null);
      } catch (requestError) {
        setError(requestError.response?.data?.message || "Failed to load order for payment");
      } finally {
        setLoading(false);
      }
    };

    loadOrder();
  }, [orderId, user?.user_id]);

  const handlePay = async () => {
    if (!order) return;
    setPaying(true);
    setError("");

    try {
      await api.post("/payments", {
        order_id: order.order_id,
        amount: order.total_amount,
        payment_mode: paymentMode,
      });
      navigate(`/summary/${order.order_id}`);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Payment failed");
    } finally {
      setPaying(false);
    }
  };

  if (loading) return <div className="page"><p className="muted">Loading payment details...</p></div>;
  if (!order) return <div className="page"><p className="error">Order not found for payment.</p></div>;

  return (
    <div className="page">
      <section className="panel payment-panel">
        <div className="section-head">
          <h2>Payment</h2>
          <p className="muted">Order #{order.order_id}</p>
        </div>

        <div className="payment-grid">
          <div className="order-preview">
            <p><strong>Restaurant:</strong> {order.restaurant_name || "N/A"}</p>
            <p><strong>Status:</strong> {order.order_status}</p>
            <p><strong>Subtotal:</strong> Rs. {Number(order.total_amount || 0).toFixed(2)}</p>
            <p><strong>Tax:</strong> Rs. {Number(order.tax_amount || 0).toFixed(2)}</p>
            <p><strong>Delivery:</strong> Rs. {Number(order.delivery_charge || 0).toFixed(2)}</p>
            <h3>Payable: Rs. {Number(order.total_amount || 0).toFixed(2)}</h3>
          </div>

          <div className="payment-form">
            <label>
              Payment Method
              <select value={paymentMode} onChange={(event) => setPaymentMode(event.target.value)}>
                <option value="CARD">Card</option>
                <option value="UPI">UPI</option>
                <option value="NETBANKING">Netbanking</option>
                <option value="COD">Cash on Delivery</option>
              </select>
            </label>

            <button type="button" onClick={handlePay} disabled={paying || order.order_status === "CONFIRMED"}>
              {order.order_status === "CONFIRMED" ? "Already Paid" : paying ? "Processing Payment..." : "Confirm Payment"}
            </button>

            <Link to={`/summary/${order.order_id}`} className="ghost-link">Back to Summary</Link>
          </div>
        </div>

        {error && <p className="error">{error}</p>}
      </section>
    </div>
  );
}
