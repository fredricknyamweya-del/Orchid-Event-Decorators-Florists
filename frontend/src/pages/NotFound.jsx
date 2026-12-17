import { Link } from "react-router-dom";
import Seo from "../components/Seo.jsx";
import { NOT_FOUND_DESCRIPTION, NOT_FOUND_TITLE } from "../seo/copy.js";

export default function NotFound() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col items-center justify-center px-6 text-center">
      <Seo
        title={NOT_FOUND_TITLE}
        description={NOT_FOUND_DESCRIPTION}
        path="/404"
        noindex
      />
      <h1 className="font-display text-5xl font-light">Page not found</h1>
      <p className="mt-4 text-sm text-wine-muted">
        The page may have moved, or the address may be incorrect.
      </p>
      <Link className="button button-dark mt-8" to="/">
        Return home
      </Link>
    </main>
  );
}