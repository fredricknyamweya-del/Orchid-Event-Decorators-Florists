import { buildWhatsAppUrl } from "../../utils/whatsapp.js";

function Contact() {
  const whatsappNumber = import.meta.env.VITE_WHATSAPP_NUMBER;
  const whatsappHref = whatsappNumber
    ? buildWhatsAppUrl("Hi Orchid, I'd like to get in touch.")
    : "#inquiry";
  const phoneNumber = "+254 7XX XXX XXX";
  const telephoneHref = "tel:+2547XXXXXXXX";

  return (
    <section aria-labelledby="contact-heading" className="contact-section" id="contact">
      <div className="mx-auto max-w-[90rem] px-5 py-16 sm:px-8 sm:py-24 lg:px-12">
        <div className="contact-heading">
          <p className="eyebrow text-rose">We’d love to hear from you</p>
          <h2
            className="mt-4 font-display text-5xl font-light leading-none sm:text-6xl"
            id="contact-heading"
          >
            Let’s talk flowers.
          </h2>
        </div>
        <div className="contact-grid">
          <div className="contact-details">
            <div className="contact-detail">
              <p className="eyebrow">Call us</p>
              <a href={telephoneHref}>{phoneNumber} [EDIT]</a>
            </div>
            <div className="contact-detail">
              <p className="eyebrow">Email</p>
              <a href="mailto:hello@orchidflorist.co.ke">
                hello@orchidflorist.co.ke [EDIT]
              </a>
            </div>
            <div className="contact-detail">
              <p className="eyebrow">Studio hours</p>
              <p>Tuesday to Saturday, 9am to 5pm [EDIT]</p>
            </div>
            <div className="contact-detail">
              <p className="eyebrow">Delivery areas</p>
              <p>Nairobi and surrounding areas [EDIT]</p>
            </div>
            <div className="contact-actions">
              <a className="button button-dark" href={telephoneHref}>
                Tap to call
              </a>
              <a
                className="button button-whatsapp"
                href={whatsappHref}
                rel={whatsappNumber ? "noopener noreferrer" : undefined}
                target={whatsappNumber ? "_blank" : undefined}
              >
                Tap to WhatsApp
              </a>
            </div>
            {!whatsappNumber && (
              <p className="contact-config-note">
                Set VITE_WHATSAPP_NUMBER in frontend/.env to enable direct WhatsApp contact.
              </p>
            )}
          </div>
          <div
            aria-label="Map placeholder for the Orchid florist service area in Nairobi. Add a verified map embed or location."
            className="contact-map-placeholder"
            role="img"
          >
            <span className="contact-map-marker" aria-hidden="true">
              O
            </span>
            <p>Nairobi, Kenya</p>
            <span>[EDIT] Add verified studio location or map embed</span>
          </div>
        </div>
      </div>
    </section>
  );
}

export default Contact;