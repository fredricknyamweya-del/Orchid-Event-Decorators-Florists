import { useState } from "react";

function OurStory() {
  const [imageFailed, setImageFailed] = useState(false);
  const storyImage = "/images/story/orchid-florist-story.jpg";

  return (
    <section aria-labelledby="story-heading" className="story-section" id="story">
      <div className="story-layout">
        {imageFailed ? (
          <div
            aria-label={`Our Story image placeholder. Add ${storyImage} to frontend/public.`}
            className="story-image-placeholder"
            role="img"
          >
            <span>Story image needed</span>
            <span>{storyImage}</span>
          </div>
        ) : (
          <img
            alt="Florist preparing a hand-tied bouquet in the Nairobi studio"
            className="story-image"
            loading="lazy"
            decoding="async"
            width="1100"
            height="1000"
            onError={() => setImageFailed(true)}
            src={storyImage}
          />
        )}
        <div className="story-copy">
          <p className="eyebrow text-rose">A little about us</p>
          <h2
            className="mt-4 font-display text-5xl font-light leading-[0.98] sm:text-6xl"
            id="story-heading"
          >
            Rooted in Nairobi, made with heart.
          </h2>
          <p>
            Orchid began with a love for flowers and the way they make ordinary
            moments feel extraordinary.
          </p>
          <p>
            We bring together fresh seasonal blooms, thoughtful details, and
            considered styling for the occasions you want to remember.
          </p>
          <p>
            Every arrangement is made by hand in Nairobi, with care from the
            first stem to the final delivery.
          </p>
          <div aria-label="Our values" className="story-values">
            <div>
              <span aria-hidden="true">01</span>
              <p>Made by hand</p>
            </div>
            <div>
              <span aria-hidden="true">02</span>
              <p>Thoughtful details</p>
            </div>
            <div>
              <span aria-hidden="true">03</span>
              <p>Nairobi, always</p>
            </div>
          </div>
          <a className="button button-dark mt-8 w-full sm:w-auto" href="#shop">
            Shop Now
          </a>
        </div>
      </div>
    </section>
  );
}

export default OurStory;