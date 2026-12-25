import { useEffect, useState } from "react";
import { api } from "../../api.js";
import Modal from "../ui/Modal.jsx";
import StarRating from "../ui/StarRating.jsx";
import ReviewForm from "../forms/ReviewForm.jsx";

function Reviews() {
  const [isReviewModalOpen, setIsReviewModalOpen] = useState(false);
  const [submittedReviews, setSubmittedReviews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setIsLoading(true);
    setLoadError("");
    api.listReviews({ signal: controller.signal })
      .then((result) => {
        if (!controller.signal.aborted) setSubmittedReviews(result);
      })
      .catch((error) => {
        if (!controller.signal.aborted) {
          setSubmittedReviews([]);
          setLoadError(error.message || "Reviews could not be loaded.");
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setIsLoading(false);
      });
    return () => controller.abort();
  }, [reloadKey]);

  const reviewCount = submittedReviews.length;
  const averageRating = reviewCount
    ? submittedReviews.reduce((total, review) => total + review.rating, 0) / reviewCount
    : null;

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
              Love notes from our customers
            </h2>
          </div>
          <div
            aria-label={averageRating === null
              ? "No published customer ratings"
              : `Customer rating ${averageRating.toFixed(1)} out of 5`}
            className="reviews-summary"
            role="group"
          >
            {averageRating === null ? (
              <span>No published ratings yet</span>
            ) : (
              <>
                <StarRating
                  label={`Customer rating ${averageRating.toFixed(1)} out of 5 stars`}
                  rating={Math.round(averageRating)}
                />
                <strong>{averageRating.toFixed(1)}</strong>
                <span>{reviewCount} published {reviewCount === 1 ? "review" : "reviews"}</span>
              </>
            )}
          </div>
        </div>
        {isLoading ? (
          <p aria-live="polite" className="reviews-state" role="status">Loading published reviews...</p>
        ) : loadError ? (
          <div className="reviews-state" role="alert">
            <p>Reviews could not be loaded. {loadError}</p>
            <button
              className="button button-dark"
              onClick={() => setReloadKey((current) => current + 1)}
              type="button"
            >
              Try again
            </button>
          </div>
        ) : reviewCount === 0 ? (
          <p className="reviews-state">No reviews have been published yet.</p>
        ) : (
          <div
            aria-label="Customer reviews"
            className="reviews-list"
            role="region"
            tabIndex={0}
          >
            {submittedReviews.map((review) => (
              <article className="review-card" key={review.id}>
                <StarRating rating={review.rating} />
                <blockquote>{review.text}</blockquote>
                <div className="review-author">
                  <strong>{review.name}</strong>
                  {review.created_at && (
                    <span>{new Date(review.created_at).toLocaleDateString()}</span>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}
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