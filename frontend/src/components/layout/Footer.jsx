import Logo from "./Logo.jsx";
import { business } from "../../data/business.js";

function Footer() {
  return (
    <footer className="site-footer">
      <div className="mx-auto flex max-w-360 flex-col items-center gap-5 px-6 py-10 text-center sm:flex-row sm:justify-between sm:text-left">
        <Logo />
        <p className="text-xs leading-6 text-[#f6f0e7]/70">
          {business.location} · {business.postalAddress}
        </p>
        <a className="footer-link" href="#contact">
          Get in touch
        </a>
      </div>
    </footer>
  );
}

export default Footer;