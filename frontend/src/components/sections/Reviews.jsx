import { useEffect, useMemo, useState } from "react";
import reviews from "../../data/reviews.js";
import { api } from "../../api.js";
import Modal from "../ui/Modal.jsx";
import StarRating from "../ui/StarRating.jsx";
import ReviewForm from "../forms/ReviewForm.jsx";

function Reviews() {
  const [isReviewModalOpen, setIsReviewModalOpen] = useState(false);
  const [submittedReviews, setSubmittedReviews] = useState([]);
  const visibleReviews = useMemo(
    () => [...submittedReviews, ...reviews],
    [submittedReviews],
  );

  useEffect(() => {
    const controller = new AbortController();
    api.listReviews({ signal: controller.signal })
      .then(setSubmittedReviews)
      .catch(() => {
        if (!controller.signal.aborted) setSubmittedReviews([]);
      });
    return () => controller.abort();
  }, []);

  const averageRating = useMemo(
    () =>
      visibleReviews.reduce((total, review) => total + review.rating, 0) /
      visibleReviews.length,
    [visibleReviews],
  );

  return (
    <section
      aria-labelledby="reviews-heading"
      className="reviews-section"
      id="reviews"
    >
      <div className="mx-auto max-w-[90rem] px-5 py-16 sm:px-8 sm:py-24 lg:px-12">
        <div className="reviews-heading-row">
          <div>
            <p className="eyebrow text-rose">Kind words</p>
            <h2
              className="mt-4 font-display text-5xl font-light leading-none sm:text-6xl"
              id="reviews-heading"
            >
              Notes from our customers
            </h2>
          </div>
          <div
            aria-label={`Customer rating ${averageRating.toFixed(1)} out of 5`}
            className="reviews-summary"
            role="group"
          >
            <StarRating
              label={`Customer rating ${averageRating.toFixed(1)} out of 5 stars`}
              rating={Math.round(averageRating)}
            />
            <strong>{averageRating.toFixed(1)}</strong>
            <span>{visibleReviews.length} customer reviews</span>
          </div>
        </div>
        <div
          aria-label="Customer reviews"
          className="reviews-list"
          role="region"
          tabIndex={0}
        >
          {visibleReviews.map((review) => (
            <article className="review-card" key={review.id}>
              <StarRating rating={review.rating} />
              <blockquote>{review.text || review.comment}</blockquote>
              <div className="review-author">
                <strong>{review.name}</strong>
                <span>{[review.occasion, review.location].filter(Boolean).join(" · ")}</span>
              </div>
            </article>
          ))}
        </div>
        <div className="reviews-action">
          <p>Recently hosted an occasion with us? We’d love to hear how it went.</p>
          <button
            className="button button-dark"
            onClick={() => setIsReviewModalOpen(true)}
            type="button"
          >
            Leave a review
          </button>
        </div>
      </div>
      <Modal
        isOpen={isReviewModalOpen}
        onClose={() => setIsReviewModalOpen(false)}
        title="Leave a review"
      >
        <ReviewForm onClose={() => setIsReviewModalOpen(false)} />
      </Modal>
    </section>
  );
}

export default Reviews;