import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { business, createWhatsAppMessage } from "../../data/business.js";

function WhatsAppIcon() {
  return (
    <svg aria-hidden="true" className="h-5 w-5" fill="currentColor" viewBox="0 0 24 24">
      <path d="M12.04 2a9.93 9.93 0 0 0-8.48 15.1L2 22l5.05-1.52A10 10 0 1 0 12.04 2Zm0 18.18c-1.48 0-2.94-.4-4.2-1.16l-.3-.18-3 .9.92-2.92-.2-.3a8.17 8.17 0 1 1 6.78 3.66Zm4.49-6.12c-.25-.12-1.48-.73-1.7-.81-.23-.08-.4-.12-.56.12-.17.25-.64.81-.78.98-.14.17-.29.19-.54.06-.25-.12-1.06-.39-2.02-1.24-.75-.67-1.25-1.49-1.4-1.74-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.14.17-.25.25-.42.08-.17.04-.31-.02-.44-.06-.12-.56-1.35-.77-1.85-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.44.06-.67.31-.23.25-.87.85-.87 2.08s.9 2.42 1.02 2.59c.12.17 1.77 2.7 4.28 3.78.6.26 1.07.41 1.44.52.6.19 1.15.16 1.58.1.48-.07 1.48-.61 1.69-1.2.21-.59.21-1.1.15-1.2-.06-.1-.23-.17-.48-.29Z" />
    </svg>
  );
}

function StickyMobileBar() {
  const whatsappHref = business.whatsappNumber
    ? buildWhatsAppUrl(createWhatsAppMessage("I'd like to get in touch."))
    : "#contact";

  return (
    <div className="sticky-mobile-bar lg:hidden">
      <a className="button button-dark flex-1" href="#shop">
        Shop Now
      </a>
      <a
        aria-label="Order via WhatsApp"
        className="mobile-whatsapp-link"
        href={whatsappHref}
        rel={whatsappHref.startsWith("https://wa.me/") ? "noopener noreferrer" : undefined}
        target={whatsappHref.startsWith("https://wa.me/") ? "_blank" : undefined}
      >
        <WhatsAppIcon />
      </a>
    </div>
  );
}

export default StickyMobileBar;