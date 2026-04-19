import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import { useCart } from "../context/CartContext";

export default function MenuPage() {
  const { addToCart } = useCart();

  const [restaurants, setRestaurants] = useState([]);
  const [foods, setFoods] = useState([]);
  const [restaurantId, setRestaurantId] = useState("");
  const [category, setCategory] = useState("");
  const [isVeg, setIsVeg] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadRestaurants = async () => {
      try {
        const response = await api.get("/restaurants");
        setRestaurants(response.data.data || []);
      } catch {
        setRestaurants([]);
      }
    };
    loadRestaurants();
  }, []);

  const queryString = useMemo(() => {
    const params = new URLSearchParams();
    if (restaurantId) params.append("restaurant_id", restaurantId);
    if (category) params.append("category", category);
    if (isVeg !== "") params.append("is_veg", isVeg);
    return params.toString();
  }, [restaurantId, category, isVeg]);

  useEffect(() => {
    const loadFoods = async () => {
      setLoading(true);
      setError("");
      try {
        const endpoint = queryString ? `/foods?${queryString}` : "/foods";
        const response = await api.get(endpoint);
        setFoods(response.data.data || []);
      } catch {
        setError("Could not load menu items");
        setFoods([]);
      } finally {
        setLoading(false);
      }
    };

    loadFoods();
  }, [queryString]);

  return (
    <div className="page">
      <section className="panel">
        <div className="section-head">
          <h2>Browse Menu</h2>
          <p className="muted">Discover dishes by restaurant, category, and food type.</p>
        </div>
        <div className="filters">
          <select value={restaurantId} onChange={(event) => setRestaurantId(event.target.value)}>
            <option value="">All Restaurants</option>
            {restaurants.map((restaurant) => (
              <option key={restaurant.restaurant_id} value={restaurant.restaurant_id}>
                {restaurant.restaurant_name || restaurant.name}
              </option>
            ))}
          </select>

          <input
            type="text"
            value={category}
            onChange={(event) => setCategory(event.target.value)}
            placeholder="Category (Starter, Main, etc.)"
          />

          <select value={isVeg} onChange={(event) => setIsVeg(event.target.value)}>
            <option value="">Veg + Non-Veg</option>
            <option value="1">Veg</option>
            <option value="0">Non-Veg</option>
          </select>
        </div>
      </section>

      {loading && <p className="muted">Loading menu...</p>}
      {error && <p className="error">{error}</p>}

      <section className="food-grid">
        {!loading && !foods.length && !error && (
          <article className="food-card empty-card">
            <h3>No dishes found</h3>
            <p className="muted">Try changing your filters or select another restaurant.</p>
          </article>
        )}
        {foods.map((food) => (
          <article key={food.food_item_id} className="food-card">
            <p className="chip">{food.restaurant_name}</p>
            <h3>{food.item_name}</h3>
            <p className="muted">{food.category}</p>
            <p className="muted">{food.description || "Freshly prepared"}</p>
            <div className="food-footer">
              <strong>Rs. {Number(food.price).toFixed(2)}</strong>
              <button
                type="button"
                onClick={() => addToCart(food)}
                disabled={Number(food.is_available) === 0}
              >
                {Number(food.is_available) === 0 ? "Unavailable" : "Add to Cart"}
              </button>
            </div>
          </article>
        ))}
      </section>
    </div>
  );
}
