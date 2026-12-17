import { Link, useParams } from "react-router-dom";
import { business, createWhatsAppMessage } from "../data/business.js";
import Seo from "../components/Seo.jsx";
import { serviceTitle } from "../seo/copy.js";
import { serviceSlug } from "../utils/routeSlugs.js";
import { buildWhatsAppUrl } from "../utils/whatsapp.js";
import NotFound from "./NotFound.jsx";

export default function ServicePage() {
  const { slug } = useParams();
  const service = business.services.find((item) => serviceSlug(item) === slug);

  if (!service) return <NotFound />;

  // [EDIT: confirm the existing profile description for service snippets.]
  const description = business.description.slice(0, 150);
  const message = createWhatsAppMessage(`I'd like to plan ${service}.`);

  return (
    <main className="mx-auto min-h-screen max-w-4xl px-5 py-10 sm:px-8 sm:py-16">
      <Seo
        title={serviceTitle(service)}
        description={description}
        path={`/services/${slug}`}
      />
      <Link className="text-sm underline underline-offset-4" to="/#shop">
        Back to Orchid
      </Link>
      <article className="mt-10">
        <h1 className="font-display text-5xl font-light">{service}</h1>
        <p className="mt-6 max-w-3xl leading-8">{business.description}</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link className="button button-dark" to="/#inquiry">
            Plan this event
          </Link>
          <a
            className="button button-whatsapp"
            href={buildWhatsAppUrl(message)}
            rel="noopener noreferrer"
            target="_blank"
          >
            Chat on WhatsApp
          </a>
        </div>
      </article>
    </main>
  );
}