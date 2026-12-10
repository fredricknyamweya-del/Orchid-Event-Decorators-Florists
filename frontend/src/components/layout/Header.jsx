import { useEffect, useState } from "react";
import { business, createWhatsAppMessage } from "../../data/business.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { useCart } from "../../context/CartContext.jsx";
import { useTheme } from "../../context/ThemeContext.jsx";
import { Link } from "react-router-dom";
import Logo from "./Logo.jsx";
import MobileMenu from "./MobileMenu.jsx";

const navigation = [
  { label: "Home", id: "home" },
  { label: "Our Story", id: "story" },
  { label: "Contact", id: "contact" },
  { label: "Inquiry", id: "inquiry" },
];

function CartIcon() {
  return (
    <svg
      aria-hidden="true"
      className="h-5 w-5"
      fill="none"
      viewBox="0 0 24 24"
    >
      <path
        d="M3.5 4.5h2l2.2 11.1a2 2 0 0 0 2 1.6h8.1a2 2 0 0 0 1.9-1.4l1.5-6.3H6.3M10 20a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Zm9 0a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.5"
      />
    </svg>
  );
}

function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const nextTheme = theme === "dark" ? "light" : "dark";

  return (
    <button
      aria-label={`Switch to ${nextTheme} mode`}
      aria-pressed={theme === "dark"}
      className="theme-toggle"
      onClick={toggleTheme}
      title={`Switch to ${nextTheme} mode`}
      type="button"
    >
      {theme === "dark" ? (
        <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
          <circle cx="12" cy="12" r="4" stroke="currentColor" strokeWidth="1.5" />
          <path
            d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"
            stroke="currentColor"
            strokeLinecap="round"
            strokeWidth="1.5"
          />
        </svg>
      ) : (
        <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
          <path
            d="M20.2 15.1A8.5 8.5 0 0 1 8.9 3.8 8.5 8.5 0 1 0 20.2 15.1Z"
            stroke="currentColor"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth="1.5"
          />
        </svg>
      )}
    </button>
  );
}

function Header({ activeSection }) {
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { itemCount, openCart } = useCart();
  const whatsappHref = business.whatsappNumber
    ? buildWhatsAppUrl(createWhatsAppMessage("I'd like to get in touch."))
    : "#contact";

  useEffect(() => {
    const updateScrollState = () => setIsScrolled(window.scrollY >= 48);

    updateScrollState();
    window.addEventListener("scroll", updateScrollState, { passive: true });

    return () => window.removeEventListener("scroll", updateScrollState);
  }, []);

  return (
    <header
      className={`site-header sticky top-0 z-40 transition-colors duration-200 ${
        isScrolled ? "site-header-scrolled" : "site-header-transparent"
      }`}
    >
      <div className="mx-auto flex min-h-19 max-w-360 items-center justify-between gap-4 px-4 sm:px-6 lg:px-10">
        <div className="min-w-0">
          <Logo />
        </div>

        <nav aria-label="Main navigation" className="hidden items-center gap-6 lg:flex">
          {navigation.map(({ label, id }) => (
            <a
              aria-current={activeSection === id ? "location" : undefined}
              className={`nav-link ${activeSection === id ? "nav-link-active" : ""}`}
              href={`#${id}`}
              key={id}
            >
              {label}
            </a>
          ))}
          <a className="button button-dark min-h-11 px-5" href="#shop">
            Shop Now
          </a>
          <ThemeToggle />
          <Link
            aria-label="Admin sign in"
            className="admin-header-link"
            to="/admin/login"
          >
            Admin sign in
          </Link>
          <button
            aria-label={`Shopping cart, ${itemCount} ${itemCount === 1 ? "item" : "items"}`}
            className="cart-link"
            onClick={openCart}
            type="button"
          >
            <CartIcon />
            <span aria-live="polite" className="cart-count">
              {itemCount}
            </span>
          </button>
        </nav>

        <div className="flex items-center gap-2 lg:hidden">
          <ThemeToggle />
          <Link
            aria-label="Admin sign in"
            className="admin-header-link"
            to="/admin/login"
          >
            <span className="admin-header-link-full">Admin sign in</span>
            <span className="admin-header-link-compact">Sign in</span>
          </Link>
          <button
            aria-label={`Shopping cart, ${itemCount} ${itemCount === 1 ? "item" : "items"}`}
            className="cart-link"
            onClick={openCart}
            type="button"
          >
            <CartIcon />
            <span aria-live="polite" className="cart-count">
              {itemCount}
            </span>
          </button>
          <button
            aria-controls="mobile-navigation"
            aria-expanded={isMenuOpen}
            aria-label={isMenuOpen ? "Close menu" : "Open menu"}
            className="menu-toggle"
            onClick={() => setIsMenuOpen((open) => !open)}
            type="button"
          >
            <span />
            <span />
          </button>
        </div>
      </div>
      <MobileMenu
        activeSection={activeSection}
        isOpen={isMenuOpen}
        navigation={navigation}
        onClose={() => setIsMenuOpen(false)}
        whatsappHref={whatsappHref}
      />
    </header>
  );
}

export default Header;