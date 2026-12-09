const deliveryAreas = [
  "CBD",
  "Westlands",
  "Kilimani",
  "Lavington",
  "Kileleshwa",
  "Karen",
  "Runda",
  "Other Nairobi area",
];

function DeliverySelect({ value, onChange }) {
  return (
    <div className="delivery-select-field">
      <label htmlFor="cart-delivery-area">Delivery area</label>
      <select
        id="cart-delivery-area"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      >
        <option value="">Select a Nairobi area</option>
        {deliveryAreas.map((area) => (
          <option key={area} value={area}>
            {area}
          </option>
        ))}
      </select>
      <p className="delivery-area-edit">[EDIT] Confirm service areas and fees.</p>
    </div>
  );
}

export default DeliverySelect;