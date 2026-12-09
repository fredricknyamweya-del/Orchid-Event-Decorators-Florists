import { business, createWhatsAppMessage } from "../../data/business.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";

function Hero() {
  const whatsappHref = business.whatsappNumber
    ? buildWhatsAppUrl(createWhatsAppMessage("I'd like to place an order."))
    : "#contact";

  return (
    <section aria-labelledby="hero-heading" className="hero-section" id="home">
      <div
        aria-label="Hero floral photography placeholder. Add an image to public/images/hero."
        className="hero-image-placeholder"
        role="img"
      >
        <span className="hero-placeholder-label">
          Hero image needed · public/images/hero/
        </span>
      </div>
      <div className="hero-content">
        <p className="eyebrow text-cream/85">{business.location}</p>
        <h1
          className="mt-5 max-w-3xl font-display text-5xl font-light leading-[0.94] sm:text-7xl lg:text-8xl"
          id="hero-heading"
        >
          Flowers for the moments that matter.
        </h1>
        <p className="mt-5 max-w-lg text-sm leading-7 text-cream/85 sm:text-base">
          Thoughtfully gathered blooms and meaningful details, made for your
          most memorable moments. [EDIT]
        </p>
        <div className="mt-8 flex w-full flex-col gap-3 sm:w-auto sm:flex-row">
          <a className="button button-light w-full sm:w-auto" href="#shop">
            Shop Now
          </a>
          <a
            aria-label={
              business.whatsappNumber
                ? "Order via WhatsApp in a new tab"
                : "Set VITE_WHATSAPP_NUMBER to enable WhatsApp ordering"
            }
            className="button button-ghost border-cream text-cream hover:border-cream hover:text-cream w-full sm:w-auto"
            href={whatsappHref}
            rel={business.whatsappNumber ? "noopener noreferrer" : undefined}
            target={business.whatsappNumber ? "_blank" : undefined}
          >
            Order via WhatsApp
          </a>
        </div>
        {!business.whatsappNumber && (
          <p className="mt-3 text-xs text-cream/80">
            Set VITE_WHATSAPP_NUMBER in frontend/.env to enable direct ordering.
          </p>
        )}
      </div>
      <a aria-label="Scroll to shop" className="hero-scroll-cue" href="#shop">
        <span>Discover</span>
        <span aria-hidden="true" className="hero-scroll-line" />
      </a>
    </section>
  );
}

export default Hero;