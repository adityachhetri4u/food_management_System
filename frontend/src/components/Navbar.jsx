import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { items } = useCart();

  return (
    <header className="navbar">
      <div className="brand-wrap">
        <p className="brand-kicker">Food Ops</p>
        <h1>Food Management System</h1>
      </div>
      <nav>
        <Link to="/menu">Menu</Link>
        <Link to="/cart">Cart ({items.length})</Link>
        {user?.role === "ADMIN" && <Link to="/admin">Admin</Link>}
        {user ? (
          <button type="button" onClick={logout} className="ghost-btn">
            Logout
          </button>
        ) : (
          <>
            <Link to="/register">Register</Link>
            <Link to="/">Login</Link>
          </>
        )}
      </nav>
    </header>
  );
}
