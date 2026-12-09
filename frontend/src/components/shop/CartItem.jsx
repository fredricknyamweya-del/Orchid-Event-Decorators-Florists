import { formatCurrency } from "../../utils/currency.js";

function CartItem({ item, onChangeQuantity, onRemove }) {
  return (
    <article className="cart-item">
      <div className="cart-item-details">
        <h3>{item.name}</h3>
        <p>{formatCurrency(item.price)} each</p>
        <div
          aria-label={`Quantity for ${item.name}`}
          className="quantity-stepper"
        >
          <button
            aria-label={`Decrease ${item.name} quantity`}
            className="quantity-button"
            disabled={item.quantity <= 1}
            onClick={() => onChangeQuantity(item.id, item.quantity - 1)}
            type="button"
          >
            <span aria-hidden="true">−</span>
          </button>
          <span aria-live="polite" className="quantity-value">
            {item.quantity}
          </span>
          <button
            aria-label={`Increase ${item.name} quantity`}
            className="quantity-button"
            onClick={() => onChangeQuantity(item.id, item.quantity + 1)}
            type="button"
          >
            <span aria-hidden="true">+</span>
          </button>
        </div>
      </div>
      <div className="cart-item-end">
        <p className="cart-item-total">
          {formatCurrency(Number(item.price) * item.quantity)}
        </p>
        <button
          aria-label={`Remove ${item.name} from cart`}
          className="cart-remove-button"
          onClick={() => onRemove(item.id)}
          type="button"
        >
          Remove
        </button>
      </div>
    </article>
  );
}

export default CartItem;