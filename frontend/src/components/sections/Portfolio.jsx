import { useState } from "react";
import portfolioEvents from "../../data/portfolio.js";

function PortfolioImage({ event }) {
  const [imageFailed, setImageFailed] = useState(false);

  if (imageFailed) {
    return (
      <div
        aria-label={`${event.title} image placeholder. Add ${event.image} to frontend/public.`}
        className="portfolio-image-placeholder"
        role="img"
      >
        <span>Event image needed</span>
        <span>{event.image}</span>
      </div>
    );
  }

  return (
    <img
      alt={event.description}
      className="portfolio-image"
      loading="lazy"
      onError={() => setImageFailed(true)}
      src={event.image}
    />
  );
}

function Portfolio() {
  return (
    <section
      aria-labelledby="portfolio-heading"
      className="portfolio-section"
      id="portfolio"
    >
      <div className="mx-auto max-w-[90rem] px-5 py-16 sm:px-8 sm:py-24 lg:px-12">
        <div className="portfolio-heading">
          <div>
            <p className="eyebrow text-rose">Moments made memorable</p>
            <h2
              className="mt-4 font-display text-5xl font-light leading-none sm:text-6xl"
              id="portfolio-heading"
            >
              A little glimpse of our work
            </h2>
          </div>
          <p className="max-w-md text-sm leading-7 text-wine-muted">
            Floral details for gatherings big and small, thoughtfully styled
            across Nairobi. [EDIT]
          </p>
        </div>
        <div className="portfolio-grid">
          {portfolioEvents.map((event) => (
            <figure className="portfolio-card" key={event.id}>
              <PortfolioImage event={event} />
              <figcaption className="portfolio-caption">
                <span>{event.title}</span>
              </figcaption>
            </figure>
          ))}
        </div>
      </div>
    </section>
  );
}

export default Portfolio;