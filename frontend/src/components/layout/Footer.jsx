import Logo from "./Logo.jsx";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";

function Footer() {
  const whatsappNumber = import.meta.env.VITE_WHATSAPP_NUMBER;
  const whatsappHref = whatsappNumber
    ? buildWhatsAppUrl(
        "Hi Orchid, I'd like to visit your studio. Could you confirm directions and opening hours?",
      )
    : null;

  return (
    <footer className="site-footer">
      <div className="mx-auto grid max-w-360 grid-cols-1 gap-10 px-6 py-10 md:grid-cols-2 lg:grid-cols-[1fr_0.7fr_1.6fr]">
        <div className="flex flex-col items-start gap-5">
          <Logo />
          <p className="text-xs leading-6 text-cream/70">
            Thoughtfully made in Nairobi. [EDIT]
          </p>
        </div>

        <nav aria-label="Footer navigation">
          <h2 className="eyebrow mb-3 text-rose">Explore</h2>
          <ul className="flex flex-col items-start">
            {[
              ["Home", "home"],
              ["Shop", "shop"],
              ["Our Story", "story"],
              ["Inquiry", "inquiry"],
              ["Contact", "contact"],
              ["Reviews", "reviews"],
            ].map(([label, id]) => (
              <li key={id}>
                <a className="footer-link text-sm" href={`#${id}`}>
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </nav>

        <section aria-labelledby="footer-location-heading">
          <h2
            className="eyebrow mb-3 text-rose"
            id="footer-location-heading"
          >
            Find us
          </h2>
          <p className="font-display text-2xl leading-tight">
            Orchid Event Decorators &amp; Florists
          </p>
          <p className="mt-2 text-sm leading-6 text-cream/85">
            [EDIT: add the street address or area name here]
          </p>
          <p className="text-sm leading-6 text-cream/85">
            Tuesday to Saturday, 9am to 5pm [EDIT]
          </p>

          <div className="mt-3 flex flex-wrap gap-x-5">
            <a
              className="footer-link text-sm"
              href="https://www.google.com/maps/dir/?api=1&destination=-1.2634768,36.760336"
              rel="noopener noreferrer"
              target="_blank"
            >
              Get directions
            </a>
            {whatsappHref ? (
              <a
                className="footer-link text-sm"
                href={whatsappHref}
                rel="noopener noreferrer"
                target="_blank"
              >
                Chat on WhatsApp
              </a>
            ) : (
              <a
                className="footer-link text-sm"
                href="#contact"
                title="Set VITE_WHATSAPP_NUMBER in frontend/.env to enable WhatsApp"
              >
                Chat on WhatsApp
              </a>
            )}
          </div>
          {!whatsappHref && (
            <p className="text-xs leading-5 text-cream/70">
              Set VITE_WHATSAPP_NUMBER in frontend/.env to enable direct WhatsApp chat.
            </p>
          )}

          <iframe
            className="mt-4 h-55 w-full rounded-md border border-[#cdbfb2] lg:h-65"
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
            src="https://www.google.com/maps?q=-1.2634768,36.760336&z=15&output=embed"
            title="Map showing the Orchid Event Decorators & Florists location"
          />
          <a
            className="footer-link mt-1 text-sm"
            href="https://maps.app.goo.gl/42CTSVhnewyqn6Tr5"
            rel="noopener noreferrer"
            target="_blank"
            title="View OrchidzEvents on Google Maps"
          >
            View on Google Maps
          </a>
        </section>
      </div>
    </footer>
  );
}

export default Footer;