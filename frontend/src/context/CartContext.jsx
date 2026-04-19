import { createContext, useContext, useMemo, useState } from "react";

const CartContext = createContext(null);

export function CartProvider({ children }) {
  const [items, setItems] = useState([]);

  const addToCart = (food) => {
    setItems((prevItems) => {
      const existing = prevItems.find((item) => item.food_item_id === food.food_item_id);
      if (existing) {
        return prevItems.map((item) =>
          item.food_item_id === food.food_item_id ? { ...item, quantity: item.quantity + 1 } : item
        );
      }
      return [...prevItems, { ...food, quantity: 1 }];
    });
  };

  const updateQuantity = (foodItemId, quantity) => {
    if (quantity <= 0) {
      setItems((prevItems) => prevItems.filter((item) => item.food_item_id !== foodItemId));
      return;
    }
    setItems((prevItems) =>
      prevItems.map((item) => (item.food_item_id === foodItemId ? { ...item, quantity } : item))
    );
  };

  const clearCart = () => setItems([]);

  const totalAmount = useMemo(
    () => items.reduce((sum, item) => sum + Number(item.price) * item.quantity, 0),
    [items]
  );

  const value = useMemo(
    () => ({
      items,
      addToCart,
      updateQuantity,
      clearCart,
      totalAmount,
    }),
    [items, totalAmount]
  );

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart() {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error("useCart must be used inside CartProvider");
  }
  return context;
}
