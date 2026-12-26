import { useState } from "react";
import { api } from "../../api.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { createWhatsAppMessage } from "../../data/business.js";

const initialForm = {
  name: "",
  phone: "",
  email: "",
  occasion: "",
  dateNeeded: "",
  budget: "",
  venue: "",
  colours: "",
  details: "",
  marketingOptIn: false,
};

function getNairobiToday() {
  const dateParts = new Intl.DateTimeFormat("en-CA", {
    day: "2-digit",
    month: "2-digit",
    timeZone: "Africa/Nairobi",
    year: "numeric",
  }).formatToParts(new Date());
  const partsByType = Object.fromEntries(
    dateParts.map(({ type, value }) => [type, value]),
  );

  return `${partsByType.year}-${partsByType.month}-${partsByType.day}`;
}

const formFields = [
  { name: "name", label: "Your name", type: "text", required: true },
  {
    name: "phone",
    label: "Phone / WhatsApp",
    type: "tel",
    required: true,
    autoComplete: "tel",
  },
  {
    name: "email",
    label: "Email (optional)",
    type: "email",
    required: false,
    autoComplete: "email",
  },
  { name: "dateNeeded", label: "Date needed", type: "date", required: true },
  {
    name: "venue",
    label: "Venue or area",
    type: "text",
    required: true,
    placeholder: "e.g. Karen, Nairobi",
  },
  {
    name: "colours",
    label: "Colours or flowers",
    type: "text",
    required: false,
    placeholder: "Your preferred palette or blooms",
  },
];

function validateForm(form) {
  const errors = {};

  if (form.name.trim().length < 2) {
    errors.name = "Please enter your name.";
  }

  const phoneDigits = form.phone.replace(/\D/g, "");
  if (phoneDigits.length < 7 || phoneDigits.length > 15) {
    errors.phone = "Enter a valid phone number, including the country code if possible.";
  }

  if (
    form.email &&
    !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())
  ) {
    errors.email = "Enter a valid email address or leave this field empty.";
  }

  if (!form.occasion) errors.occasion = "Choose an occasion.";
  if (!form.dateNeeded) {
    errors.dateNeeded = "Choose the date you need the flowers.";
  } else if (form.dateNeeded < getNairobiToday()) {
    errors.dateNeeded = "Choose today or a future date.";
  }

  if (!form.venue.trim()) errors.venue = "Add the venue or delivery area.";
  if (form.details.trim().length < 10) {
    errors.details = "Please share a few details (at least 10 characters).";
  }

  return errors;
}

function buildInquiryMessage(form) {
  return [
    createWhatsAppMessage("I'd like to make an event inquiry."),
    `Name: ${form.name.trim()}`,
    `Phone / WhatsApp: ${form.phone.trim()}`,
    `Email: ${form.email.trim() || "Not provided"}`,
    `Occasion: ${form.occasion}`,
    `Date needed: ${form.dateNeeded}`,
    `Budget range: ${form.budget || "Not specified"}`,
    `Venue or area: ${form.venue.trim()}`,
    `Colours or flowers: ${form.colours.trim() || "Not specified"}`,
    `Details: ${form.details.trim()}`,
  ].join("\n");
}

function InquiryForm() {
  const [form, setForm] = useState(initialForm);
  const [errors, setErrors] = useState({});
  const [success, setSuccess] = useState(false);
  const [whatsappUrl, setWhatsappUrl] = useState("");
  const [whatsappError, setWhatsappError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((currentForm) => ({
      ...currentForm,
      [name]: event.target.type === "checkbox" ? event.target.checked : value,
    }));
    setErrors((currentErrors) => ({ ...currentErrors, [name]: "" }));
    setSuccess(false);
    setWhatsappUrl("");
    setWhatsappError("");
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const validationErrors = validateForm(form);
    setErrors(validationErrors);
    setSuccess(false);
    setWhatsappUrl("");
    setWhatsappError("");

    if (Object.keys(validationErrors).length > 0) return;

    setIsSubmitting(true);
    try {
      const nextWhatsappUrl = buildWhatsAppUrl(buildInquiryMessage(form));
      await api.submitInquiry({
        name: form.name.trim(),
        phone: form.phone.trim(),
        email: form.email.trim() || null,
        occasion: form.occasion,
        event_date: form.dateNeeded,
        venue: form.venue.trim(),
        preferences: [
          form.budget ? `Budget: ${form.budget}` : "",
          form.colours.trim() ? `Colours: ${form.colours.trim()}` : "",
        ].filter(Boolean).join("\n"),
        details: form.details.trim(),
        marketing_opt_in: form.marketingOptIn,
      });
      setWhatsappUrl(nextWhatsappUrl);
      setSuccess(true);
    } catch (error) {
      setWhatsappError(error.message);
      setErrors((current) => ({
        ...current,
        ...(error.fieldErrors || []).reduce((result, fieldError) => ({
          ...result,
          [fieldError.field]: fieldError.message,
        }), {}),
      }));
    } finally {
      setIsSubmitting(false);
    }
  };

  const renderError = (name) =>
    errors[name] ? (
      <span className="field-error" id={`inquiry-${name}-error`}>
        {errors[name]}
      </span>
    ) : null;

  return (
    <div className="inquiry-form-wrap">
      {success ? (
        <div aria-live="polite" className="inquiry-success" role="status">
          <p className="eyebrow">Inquiry prepared</p>
          <h3>Thank you, {form.name.trim()}.</h3>
          <p>Your inquiry is saved. Open WhatsApp to continue the conversation.</p>
          {whatsappUrl && (
            <a
              className="button button-whatsapp mt-5"
              href={whatsappUrl}
              rel="noopener noreferrer"
              target="_blank"
            >
              Open WhatsApp
            </a>
          )}
          <button
            className="button button-light mt-5"
            onClick={() => {
              setForm(initialForm);
              setSuccess(false);
              setWhatsappUrl("");
            }}
            type="button"
          >
            Send another inquiry
          </button>
        </div>
      ) : (
        <form className="inquiry-form" noValidate onSubmit={handleSubmit}>
          <div className="inquiry-fields-grid">
            {formFields.map((field) => (
              <div className="inquiry-field" key={field.name}>
                <label htmlFor={`inquiry-${field.name}`}>
                  {field.label}
                  {field.required && <span aria-hidden="true"> *</span>}
                </label>
                <input
                  autoComplete={field.autoComplete}
                  aria-describedby={
                    errors[field.name] ? `inquiry-${field.name}-error` : undefined
                  }
                  aria-invalid={Boolean(errors[field.name])}
                  id={`inquiry-${field.name}`}
                  min={field.name === "dateNeeded" ? getNairobiToday() : undefined}
                  name={field.name}
                  onChange={handleChange}
                  placeholder={field.placeholder}
                  required={field.required}
                  type={field.type}
                  value={form[field.name]}
                />
                {renderError(field.name)}
              </div>
            ))}

            <div className="inquiry-field">
              <label htmlFor="inquiry-occasion">
                Occasion <span aria-hidden="true">*</span>
              </label>
              <select
                aria-describedby={
                  errors.occasion ? "inquiry-occasion-error" : undefined
                }
                aria-invalid={Boolean(errors.occasion)}
                id="inquiry-occasion"
                name="occasion"
                onChange={handleChange}
                required
                value={form.occasion}
              >
                <option value="">Select an occasion</option>
                <option value="Wedding">Wedding</option>
                <option value="Birthday">Birthday</option>
                <option value="Anniversary">Anniversary</option>
                <option value="Corporate event">Corporate event</option>
                <option value="Church event">Church event</option>
                <option value="Baby shower">Baby shower</option>
                <option value="Other">Other</option>
              </select>
              {renderError("occasion")}
            </div>

            <div className="inquiry-field">
              <label htmlFor="inquiry-budget">Budget range</label>
              <select
                id="inquiry-budget"
                name="budget"
                onChange={handleChange}
                value={form.budget}
              >
                <option value="">Select a range</option>
                <option value="Under KSh 10,000">Under KSh 10,000</option>
                <option value="KSh 10,000–30,000">KSh 10,000–30,000</option>
                <option value="KSh 30,000–60,000">KSh 30,000–60,000</option>
                <option value="Over KSh 60,000">Over KSh 60,000</option>
              </select>
            </div>
          </div>

          <div className="inquiry-field inquiry-details-field">
            <label htmlFor="inquiry-details">
              Tell us a little more <span aria-hidden="true">*</span>
            </label>
            <textarea
              aria-describedby={
                errors.details ? "inquiry-details-error" : undefined
              }
              aria-invalid={Boolean(errors.details)}
              id="inquiry-details"
              maxLength={1500}
              name="details"
              onChange={handleChange}
              placeholder="Share the details that will help us understand your plans."
              required
              rows={5}
              value={form.details}
            />
            {renderError("details")}
          </div>

          <label className="mt-6 flex items-start gap-3 text-sm" htmlFor="inquiry-marketing-opt-in">
            <input
              checked={form.marketingOptIn}
              id="inquiry-marketing-opt-in"
              name="marketingOptIn"
              onChange={handleChange}
              type="checkbox"
            />
            <span>Send me occasional WhatsApp offers and updates.</span>
          </label>

          <button className="button button-light mt-6 w-full sm:w-auto" disabled={isSubmitting} type="submit">
            {isSubmitting ? "Saving inquiry..." : "Send Inquiry via WhatsApp"}
          </button>
          {whatsappError && (
            <p aria-live="assertive" className="form-submit-error" role="alert">
              {whatsappError}
            </p>
          )}
        </form>
      )}
    </div>
  );
}

export default InquiryForm;