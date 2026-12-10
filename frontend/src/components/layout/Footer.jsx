import { business } from "../../data/business.js";

function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="site-footer">
      <div className="mx-auto max-w-360 px-6 py-6 text-center">
        <p className="text-xs leading-6 text-[#f6f0e7]/70">
          © {currentYear} {business.name}. All rights reserved.
        </p>
      </div>
    </footer>
  );
}

export default Footer;