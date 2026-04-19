import { NavLink } from "react-router-dom";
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
        <NavLink to="/menu">Menu</NavLink>
        {user && <NavLink to="/orders">Orders</NavLink>}
        {user && <NavLink to="/profile">Profile</NavLink>}
        <NavLink to="/cart">Cart ({items.length})</NavLink>
        {user?.role === "ADMIN" && <NavLink to="/admin">Admin</NavLink>}
        {user ? (
          <>
            <span className="user-chip">{user.full_name || user.username || "User"}</span>
            <button type="button" onClick={logout} className="ghost-btn">
              Logout
            </button>
          </>
        ) : (
          <>
            <NavLink to="/register">Register</NavLink>
            <NavLink to="/">Login</NavLink>
          </>
        )}
      </nav>
    </header>
  );
}
