import { useEffect, useRef, useState } from "react";
import { useCart } from "../../context/CartContext.jsx";
import { useFocusTrap } from "../../hooks/useFocusTrap.js";
import { useScrollLock } from "../../hooks/useScrollLock.js";
import { formatCurrency } from "../../utils/currency.js";
import { getSameDayCutoffMessage } from "../../utils/delivery.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { api } from "../../api.js";
import { business, createWhatsAppMessage } from "../../data/business.js";
import CartItem from "./CartItem.jsx";
import DeliverySelect from "./DeliverySelect.jsx";

function WhatsAppIcon() {
  return (
    <svg
      aria-hidden="true"
      className="h-5 w-5 shrink-0"
      fill="currentColor"
      viewBox="0 0 24 24"
    >
      <path d="M12.04 2a9.93 9.93 0 0 0-8.48 15.1L2 22l5.05-1.52A10 10 0 1 0 12.04 2Zm0 18.18c-1.48 0-2.94-.4-4.2-1.16l-.3-.18-3 .9.92-2.92-.2-.3a8.17 8.17 0 1 1 6.78 3.66Zm4.49-6.12c-.25-.12-1.48-.73-1.7-.81-.23-.08-.4-.12-.56.12-.17.25-.64.81-.78.98-.14.17-.29.19-.54.06-.25-.12-1.06-.39-2.02-1.24-.75-.67-1.25-1.49-1.4-1.74-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.14.17-.25.25-.42.08-.17.04-.31-.02-.44-.06-.12-.56-1.35-.77-1.85-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.44.06-.67.31-.23.25-.87.85-.87 2.08s.9 2.42 1.02 2.59c.12.17 1.77 2.7 4.28 3.78.6.26 1.07.41 1.44.52.6.19 1.15.16 1.58.1.48-.07 1.48-.61 1.69-1.2.21-.59.21-1.1.15-1.2-.06-.1-.23-.17-.48-.29Z" />
    </svg>
  );
}

function CartDrawer() {
  const {
    items,
    subtotal,
    clearCart,
    cartNotice,
    clearCartNotice,
    isCartOpen,
    closeCart,
    removeItem,
    changeQuantity,
  } = useCart();
  const [deliveryArea, setDeliveryArea] = useState("");
  const [cardMessage, setCardMessage] = useState("");
  const [customerName, setCustomerName] = useState("");
  const [customerPhone, setCustomerPhone] = useState("");
  const [marketingOptIn, setMarketingOptIn] = useState(false);
  const [orderWhatsappUrl, setOrderWhatsappUrl] = useState("");
  const [orderReference, setOrderReference] = useState("");
  const [orderError, setOrderError] = useState("");
  const [isSubmittingOrder, setIsSubmittingOrder] = useState(false);
  const drawerRef = useRef(null);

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
      setCustomerName("");
      setCustomerPhone("");
      setOrderWhatsappUrl("");
      setOrderReference("");
      setOrderError("");
    }
  }, [isCartOpen]);

  async function saveOrder() {
    if (isSubmittingOrder) return;
    setOrderError("");
    if (!customerName.trim() || !customerPhone.trim() || !deliveryArea) {
      setOrderError("Enter your name and phone number, then choose a delivery area.");
      return;
    }

    setIsSubmittingOrder(true);
    try {
      const savedOrder = await api.submitOrder({
        name: customerName.trim(),
        phone: customerPhone.trim(),
        delivery_area: deliveryArea,
        card_message: cardMessage.trim() || null,
        items: items.map(({ id, quantity }) => ({ id, quantity })),
        marketing_opt_in: marketingOptIn,
      });
      const savedMessage = [
        createWhatsAppMessage(`I'd like to confirm order ${savedOrder.public_ref}:`),
        ...items.map(
          (item) =>
            `• ${item.name} x ${item.quantity} — ${formatCurrency(Number(item.price) * item.quantity)}`,
        ),
        `Subtotal: ${formatCurrency(savedOrder.subtotal)}`,
        `Delivery area: ${deliveryArea}`,
        `Delivery fee: ${savedOrder.delivery_fee === null ? "To be confirmed" : formatCurrency(savedOrder.delivery_fee)}`,
        `Customer: ${customerName.trim()}`,
        `Phone: ${customerPhone.trim()}`,
        `Card message: ${cardMessage.trim() || "None"}`,
      ].join("\n");
      setOrderReference(savedOrder.public_ref);
      setOrderWhatsappUrl(buildWhatsAppUrl(savedMessage));
    } catch (error) {
      setOrderError(error.message);
    } finally {
      setIsSubmittingOrder(false);
    }
  }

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

        {cartNotice && (
          <p aria-live="polite" className="cart-config-note" role="status">
            {cartNotice}{" "}
            <button onClick={clearCartNotice} type="button">Dismiss</button>
          </p>
        )}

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

                <div className="card-message-field">
                  <label htmlFor="cart-customer-name">Your name</label>
                  <input
                    autoComplete="name"
                    id="cart-customer-name"
                    onChange={(event) => setCustomerName(event.target.value)}
                    value={customerName}
                  />
                </div>
                <div className="card-message-field">
                  <label htmlFor="cart-customer-phone">Phone / WhatsApp</label>
                  <input
                    autoComplete="tel"
                    id="cart-customer-phone"
                    onChange={(event) => setCustomerPhone(event.target.value)}
                    type="tel"
                    value={customerPhone}
                  />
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

              <label className="mt-3 flex items-start gap-3 text-sm" htmlFor="cart-marketing-opt-in">
                <input
                  checked={marketingOptIn}
                  id="cart-marketing-opt-in"
                  onChange={(event) => setMarketingOptIn(event.target.checked)}
                  type="checkbox"
                />
                <span>Send me occasional WhatsApp offers and updates.</span>
              </label>

              <div aria-live="polite" className="cart-subtotal-row">
                <span>Subtotal</span>
                <strong>{formatCurrency(subtotal)}</strong>
              </div>
              <p className="cart-cutoff-note">{getSameDayCutoffMessage()}</p>
            </div>

            <footer className="cart-drawer-footer">
              {orderWhatsappUrl ? (
                <div aria-live="polite" className="cart-order-saved" role="status">
                  <p>Order {orderReference} saved. Continue on WhatsApp to confirm delivery and payment.</p>
                  <a
                    className="button button-whatsapp w-full gap-2"
                    href={orderWhatsappUrl}
                    onClick={() => {
                      clearCart();
                      closeCart();
                    }}
                    rel="noopener noreferrer"
                    target="_blank"
                  >
                    <WhatsAppIcon />
                    Continue on WhatsApp
                  </a>
                </div>
              ) : (
                <button
                  className="button button-whatsapp w-full gap-2"
                  disabled={isSubmittingOrder || !business.whatsappNumber}
                  onClick={saveOrder}
                  type="button"
                >
                  <WhatsAppIcon />
                  {isSubmittingOrder ? "Saving order..." : "Save Order & Continue"}
                </button>
              )}
              {orderError && <p className="cart-config-note" role="alert">{orderError}</p>}
              {!business.whatsappNumber && (
                <p className="cart-config-note">
                  Set VITE_WHATSAPP_NUMBER in frontend/.env to enable ordering.
                </p>
              )}
              <p className="cart-delivery-note">Delivery fees are confirmed via WhatsApp.</p>
            </footer>
          </>
        )}
      </section>
    </div>
  );
}

export default CartDrawer;