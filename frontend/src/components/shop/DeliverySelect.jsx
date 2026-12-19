import { useEffect, useState } from "react";
import { api } from "../../api.js";

function DeliverySelect({ value, onChange }) {
  const [areas, setAreas] = useState([]);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    api.deliveryAreas({ signal: controller.signal })
      .then(setAreas)
      .catch((error) => {
        if (!controller.signal.aborted) setLoadError(error.message);
      });
    return () => controller.abort();
  }, []);

  return (
    <div className="delivery-select-field">
      <label htmlFor="cart-delivery-area">Delivery area</label>
      <select
        id="cart-delivery-area"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      >
        <option value="">Select a Nairobi area</option>
        {areas.map((area) => (
          <option key={area.name} value={area.name}>
            {area.name}{area.fee_kes === null ? " · fee confirmed on WhatsApp" : ` · KSh ${area.fee_kes}`}
          </option>
        ))}
      </select>
      {loadError && <p className="field-error" role="alert">Could not load delivery areas: {loadError}</p>}
      <p className="delivery-area-note">Delivery fees are confirmed with you on WhatsApp.</p>
    </div>
  );
}

export default DeliverySelect;