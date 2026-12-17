import { business } from "../../data/business.js";
import { Link } from "react-router-dom";
import { serviceSlug } from "../../utils/routeSlugs.js";

function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="site-footer">
      <div className="mx-auto max-w-360 px-6 py-6 text-center">
        <nav aria-label="Our services" className="mb-5">
          <ul className="flex flex-wrap justify-center gap-x-5 gap-y-2 text-xs">
            {business.services.map((service) => (
              <li key={service}>
                <Link
                  className="underline-offset-4 hover:underline"
                  to={`/services/${serviceSlug(service)}`}
                >
                  {service}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <p className="text-xs leading-6 text-[#f6f0e7]/70">
          © {currentYear} {business.name}. All rights reserved.
        </p>
      </div>
    </footer>
  );
}

export default Footer;