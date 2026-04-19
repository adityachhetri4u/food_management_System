import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function AdminPage() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadStats = async () => {
      try {
        const response = await api.get("/admin/stats");
        setStats(response.data.data);
      } catch (requestError) {
        setError(requestError.response?.data?.message || "Could not load admin stats");
      }
    };
    loadStats();
  }, []);

  if (error) return <div className="page"><p className="error">{error}</p></div>;
  if (!stats) return <div className="page"><p className="muted">Loading admin dashboard...</p></div>;

  return (
    <div className="page">
      <section className="panel">
        <h2>Admin Dashboard</h2>
        <div className="stats-grid">
          <article className="stat-card"><p>Total Orders</p><strong>{stats.total_orders}</strong></article>
          <article className="stat-card"><p>Total Revenue</p><strong>Rs. {Number(stats.total_revenue).toFixed(2)}</strong></article>
          <article className="stat-card"><p>Total Users</p><strong>{stats.total_users}</strong></article>
          <article className="stat-card"><p>Total Restaurants</p><strong>{stats.total_restaurants}</strong></article>
        </div>
      </section>
    </div>
  );
}
