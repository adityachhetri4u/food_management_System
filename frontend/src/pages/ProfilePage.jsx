import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";

export default function ProfilePage() {
  const { user, updateLocalProfile } = useAuth();
  const [form, setForm] = useState({
    full_name: "",
    username: "",
    email: "",
    phone: "",
    address: "",
    city: "",
    state: "",
  });
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    setForm({
      full_name: user?.full_name || "",
      username: user?.username || "",
      email: user?.email || "",
      phone: user?.phone || "",
      address: user?.address || "",
      city: user?.city || "",
      state: user?.state || "",
    });
  }, [user]);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSave = (event) => {
    event.preventDefault();
    updateLocalProfile(form);
    setSaved(true);
    window.setTimeout(() => setSaved(false), 1800);
  };

  return (
    <div className="page">
      <section className="panel">
        <div className="section-head">
          <h2>User Profile</h2>
          <p className="muted">Manage your account details used in this app session.</p>
        </div>

        <form className="form-grid profile-grid" onSubmit={handleSave}>
          <label>
            Full Name
            <input name="full_name" value={form.full_name} onChange={handleChange} required />
          </label>

          <label>
            Username
            <input name="username" value={form.username} onChange={handleChange} />
          </label>

          <label>
            Email
            <input type="email" name="email" value={form.email} onChange={handleChange} required />
          </label>

          <label>
            Phone
            <input name="phone" value={form.phone} onChange={handleChange} />
          </label>

          <label>
            Address
            <input name="address" value={form.address} onChange={handleChange} />
          </label>

          <label>
            City
            <input name="city" value={form.city} onChange={handleChange} />
          </label>

          <label>
            State
            <input name="state" value={form.state} onChange={handleChange} />
          </label>

          <button type="submit">Save Profile</button>
        </form>

        {saved && <p className="success">Profile saved locally.</p>}
      </section>
    </div>
  );
}
