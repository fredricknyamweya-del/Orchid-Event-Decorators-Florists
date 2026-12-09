import { useEffect, useRef, useState } from "react";
import { useCart } from "../../context/CartContext.jsx";
import { useFocusTrap } from "../../hooks/useFocusTrap.js";
import { useScrollLock } from "../../hooks/useScrollLock.js";
import { formatCurrency } from "../../utils/currency.js";
import { getSameDayCutoffMessage } from "../../utils/delivery.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import CartItem from "./CartItem.jsx";
import DeliverySelect from "./DeliverySelect.jsx";

function CartDrawer() {
  const {
    items,
    subtotal,
    isCartOpen,
    closeCart,
    removeItem,
    changeQuantity,
  } = useCart();
  const [deliveryArea, setDeliveryArea] = useState("");
  const [cardMessage, setCardMessage] = useState("");
  const drawerRef = useRef(null);
  const whatsappNumber = import.meta.env.VITE_WHATSAPP_NUMBER;

  useScrollLock(isCartOpen);
  useFocusTrap(drawerRef, isCartOpen);

  useEffect(() => {
    if (!isCartOpen) return undefined;

    const closeOnEscape = (event) => {
      if (event.key === "Escape") closeCart();
    };

    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [closeCart, isCartOpen]);

  useEffect(() => {
    if (!isCartOpen) {
      setDeliveryArea("");
      setCardMessage("");
    }
  }, [isCartOpen]);

  const orderMessage = [
    "Hi Orchid, I'd like to place an order:",
    ...items.map(
      (item) =>
        `• ${item.name} x ${item.quantity} — ${formatCurrency(Number(item.price) * item.quantity)}`,
    ),
    `Subtotal: ${formatCurrency(subtotal)}`,
    `Delivery area: ${deliveryArea || "Not selected"}`,
    `Card message: ${cardMessage.trim() || "None"}`,
  ].join("\n");
  const checkoutHref =
    items.length > 0 && whatsappNumber
      ? buildWhatsAppUrl(orderMessage)
      : undefined;

  return (
    <div
      aria-hidden={!isCartOpen}
      className={`cart-drawer-layer ${isCartOpen ? "cart-drawer-layer-open" : ""}`}
      inert={!isCartOpen}
    >
      <button
        aria-label="Close cart"
        className="cart-drawer-backdrop"
        onClick={closeCart}
        tabIndex={isCartOpen ? 0 : -1}
        type="button"
      />
      <section
        aria-labelledby="cart-drawer-title"
        aria-modal="true"
        className="cart-drawer"
        ref={drawerRef}
        role="dialog"
        tabIndex={-1}
      >
        <header className="cart-drawer-header">
          <div>
            <p className="eyebrow text-rose">Your selection</p>
            <h2 id="cart-drawer-title">Shopping bag</h2>
          </div>
          <button
            aria-label="Close shopping cart"
            className="cart-close-button"
            onClick={closeCart}
            type="button"
          >
            <span aria-hidden="true">×</span>
          </button>
        </header>

        {items.length === 0 ? (
          <div className="cart-empty-state">
            <p className="font-display text-3xl italic">A little room for flowers.</p>
            <p>Your cart is empty. Find something thoughtful to send.</p>
            <a className="button button-dark mt-5" href="#shop" onClick={closeCart}>
              Shop Now
            </a>
          </div>
        ) : (
          <>
            <div className="cart-drawer-content">
              <div aria-label="Cart items" className="cart-items-list">
                {items.map((item) => (
                  <CartItem
                    item={item}
                    key={item.id}
                    onChangeQuantity={changeQuantity}
                    onRemove={removeItem}
                  />
                ))}
              </div>

              <DeliverySelect onChange={setDeliveryArea} value={deliveryArea} />

              <div className="card-message-field">
                <label htmlFor="cart-card-message">Message for the card</label>
                <textarea
                  id="cart-card-message"
                  maxLength={300}
                  onChange={(event) => setCardMessage(event.target.value)}
                  placeholder="Add a personal note (optional)"
                  rows={3}
                  value={cardMessage}
                />
              </div>

              <div aria-live="polite" className="cart-subtotal-row">
                <span>Subtotal</span>
                <strong>{formatCurrency(subtotal)}</strong>
              </div>
              <p className="cart-cutoff-note">{getSameDayCutoffMessage()}</p>
            </div>

            <footer className="cart-drawer-footer">
              {checkoutHref ? (
                <a
                  className="button button-whatsapp w-full"
                  href={checkoutHref}
                  onClick={closeCart}
                  rel="noopener noreferrer"
                  target="_blank"
                >
                  Send Order List via WhatsApp
                </a>
              ) : (
                <button
                  className="button button-whatsapp w-full"
                  disabled
                  type="button"
                >
                  Send Order List via WhatsApp
                </button>
              )}
              {!whatsappNumber && (
                <p className="cart-config-note">
                  Set VITE_WHATSAPP_NUMBER in frontend/.env to enable ordering.
                </p>
              )}
              <p className="cart-delivery-edit">[EDIT] Delivery fees are confirmed via WhatsApp.</p>
            </footer>
          </>
        )}
      </section>
    </div>
  );
}

export default CartDrawer;