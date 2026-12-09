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
          <div className="min-w-0">
            <p className="eyebrow text-rose">Find us</p>
            <h3 className="mt-2 font-display text-3xl font-normal leading-tight">
              Orchid Event Decorators &amp; Florists
            </h3>
            <p className="mt-2 text-sm leading-6 text-wine-muted">
              [EDIT: add the street address or area name here]
            </p>
            <p className="text-sm leading-6 text-wine-muted">
              Tuesday to Saturday, 9am to 5pm [EDIT]
            </p>
            <div className="mt-3 flex flex-wrap gap-x-5">
              <a
                className="inline-flex min-h-11 items-center text-sm font-semibold text-wine-brown underline-offset-4 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-rose focus-visible:outline-offset-2"
                href="https://www.google.com/maps/dir/?api=1&destination=-1.2634768,36.760336"
                rel="noopener noreferrer"
                target="_blank"
              >
                Get directions
              </a>
              <a
                className="inline-flex min-h-11 items-center text-sm font-semibold text-wine-brown underline-offset-4 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-rose focus-visible:outline-offset-2"
                href={
                  whatsappNumber
                    ? buildWhatsAppUrl(
                        "Hi Orchid, I'd like to visit your studio. Could you confirm directions and opening hours?",
                      )
                    : "#inquiry"
                }
                rel={whatsappNumber ? "noopener noreferrer" : undefined}
                target={whatsappNumber ? "_blank" : undefined}
              >
                Chat on WhatsApp
              </a>
            </div>
            {!whatsappNumber && (
              <p className="contact-config-note">
                Set VITE_WHATSAPP_NUMBER in frontend/.env to enable direct WhatsApp contact.
              </p>
            )}
            <iframe
              className="mt-4 h-55 w-full border border-[#cdbfb2] lg:h-65"
              loading="lazy"
              referrerPolicy="no-referrer-when-downgrade"
              src="https://www.google.com/maps?q=-1.2634768,36.760336&z=15&output=embed"
              title="Map showing the Orchid Event Decorators & Florists location"
            />
            <a
              className="inline-flex min-h-11 items-center text-sm font-semibold text-wine-brown underline-offset-4 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-rose focus-visible:outline-offset-2"
              href="https://maps.app.goo.gl/42CTSVhnewyqn6Tr5"
              rel="noopener noreferrer"
              target="_blank"
              title="View OrchidzEvents on Google Maps"
            >
              View on Google Maps
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}

export default Contact;