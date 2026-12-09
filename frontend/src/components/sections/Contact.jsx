import { business, createWhatsAppMessage } from "../../data/business.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";

function Contact() {
  const whatsappHref = business.whatsappNumber
    ? buildWhatsAppUrl(createWhatsAppMessage("I'd like to get in touch."))
    : "#inquiry";

  return (
    <section aria-labelledby="contact-heading" className="contact-section" id="contact">
      <div className="mx-auto max-w-360 px-5 py-16 sm:px-8 sm:py-24 lg:px-12">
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
            <div className="contact-detail contact-phone-detail">
              <p className="eyebrow">Call us</p>
              <div className="contact-phone-list">
                {business.phones.map((phone, index) => (
                  <a
                    className="contact-phone"
                    href={phone.href}
                    key={phone.href}
                    aria-label={`Call number ${index + 1}: ${phone.international}`}
                  >
                    <span className="contact-phone-label">Number {index + 1}</span>
                    <span>{phone.international}</span>
                  </a>
                ))}
              </div>
            </div>
            <div className="contact-detail">
              <p className="eyebrow">Email</p>
              <a href={`mailto:${business.email}`}>
                {business.email}
              </a>
            </div>
            <div className="contact-detail">
              <p className="eyebrow">Our Working Hours</p>
              <p className="contact-working-hours">
                Mon - Sat: 9:00 AM - 6:00 PM
                <br />
                Sunday: Closed
              </p>
            </div>
            <div className="contact-detail">
              <p className="eyebrow">Postal address</p>
              <p>{business.postalAddress}</p>
            </div>
            <div className="contact-actions">
              {business.phones.map((phone, index) => (
                <a className="button button-dark" href={phone.href} key={phone.href}>
                  {index === 0 ? "Call us" : "Call alternate number"}
                </a>
              ))}
              <a
                className="button button-whatsapp"
                href={whatsappHref}
                rel={business.whatsappNumber ? "noopener noreferrer" : undefined}
                target={business.whatsappNumber ? "_blank" : undefined}
              >
                Tap to WhatsApp
              </a>
            </div>
            {!business.whatsappNumber && (
              <p className="contact-config-note">
                Set VITE_WHATSAPP_NUMBER in frontend/.env to enable direct WhatsApp contact.
              </p>
            )}
          </div>
          <div className="min-w-0">
            <p className="eyebrow text-rose">Find us</p>
            <h3 className="mt-2 font-display text-3xl font-normal leading-tight">
              {business.name}
            </h3>
            <p className="mt-2 text-sm leading-6 text-wine-muted">
              {business.location}
            </p>
            <p className="contact-working-hours text-sm leading-6 text-wine-muted">
              Mon - Sat: 9:00 AM - 6:00 PM
              <br />
              Sunday: Closed
            </p>
            <div className="mt-3 flex flex-wrap gap-x-5">
              <a
                className="inline-flex min-h-11 items-center text-sm font-semibold text-wine-brown underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-rose focus-visible:outline-offset-2"
                href="https://www.google.com/maps/dir/?api=1&destination=-1.2634768,36.760336"
                rel="noopener noreferrer"
                target="_blank"
              >
                Get directions
              </a>
              <a
                className="inline-flex min-h-11 items-center text-sm font-semibold text-wine-brown underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-rose focus-visible:outline-offset-2"
                href={
                  business.whatsappNumber
                    ? buildWhatsAppUrl(
                        createWhatsAppMessage(
                          "I'd like to visit your studio. Could you confirm directions and opening hours?",
                        ),
                      )
                    : "#inquiry"
                }
                rel={business.whatsappNumber ? "noopener noreferrer" : undefined}
                target={business.whatsappNumber ? "_blank" : undefined}
              >
                Chat on WhatsApp
              </a>
            </div>
            {!business.whatsappNumber && (
              <p className="contact-config-note">
                Set VITE_WHATSAPP_NUMBER in frontend/.env to enable direct WhatsApp contact.
              </p>
            )}
            <div className="contact-map-frame mt-4">
              <iframe
                className="contact-map"
                loading="lazy"
                referrerPolicy="no-referrer-when-downgrade"
                src="https://www.google.com/maps?q=-1.2634768,36.760336&z=15&output=embed"
                title={`Map showing the ${business.name} location`}
              />
            </div>
            <a
              className="inline-flex min-h-11 items-center text-sm font-semibold text-wine-brown underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-rose focus-visible:outline-offset-2"
              href="https://maps.app.goo.gl/42CTSVhnewyqn6Tr5"
              rel="noopener noreferrer"
              target="_blank"
              title={`View ${business.mapListingName} on Google Maps`}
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