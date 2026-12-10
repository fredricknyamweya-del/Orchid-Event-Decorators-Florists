import { useEffect } from "react";
import { Link } from "react-router-dom";

function MobileMenu({
  activeSection,
  isOpen,
  navigation,
  onClose,
  whatsappHref,
}) {
  useEffect(() => {
    if (!isOpen) return undefined;

    const closeOnEscape = (event) => {
      if (event.key === "Escape") onClose();
    };

    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [isOpen, onClose]);

  return (
    <div
      aria-hidden={!isOpen}
      className={`mobile-menu lg:hidden ${isOpen ? "mobile-menu-open" : ""}`}
      id="mobile-navigation"
      inert={!isOpen}
    >
      <nav aria-label="Mobile navigation" className="flex flex-col">
        {navigation.map(({ label, id }) => (
          <a
            aria-current={activeSection === id ? "location" : undefined}
            className={`mobile-menu-link ${activeSection === id ? "nav-link-active" : ""}`}
            href={`#${id}`}
            key={id}
            onClick={onClose}
          >
            {label}
          </a>
        ))}
        <a
          className="button button-dark mt-5 w-full"
          href="#shop"
          onClick={onClose}
        >
          Shop Now
        </a>
        <a
          className="button button-whatsapp mt-3 w-full"
          href={whatsappHref}
          onClick={onClose}
          rel={whatsappHref.startsWith("https://wa.me/") ? "noopener noreferrer" : undefined}
          target={whatsappHref.startsWith("https://wa.me/") ? "_blank" : undefined}
        >
          WhatsApp
        </a>
        <Link
          className="mobile-menu-link mt-3"
          onClick={onClose}
          to="/admin/login"
        >
          Admin sign in
        </Link>
      </nav>
    </div>
  );
}

export default MobileMenu;