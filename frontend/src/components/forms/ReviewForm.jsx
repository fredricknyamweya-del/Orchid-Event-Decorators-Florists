import { useState } from "react";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { createWhatsAppMessage } from "../../data/business.js";
import { api } from "../../api.js";
import StarRating from "../ui/StarRating.jsx";

function ReviewForm({ onClose }) {
  const [name, setName] = useState("");
  const [rating, setRating] = useState(0);
  const [review, setReview] = useState("");
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState("");
  const [whatsappUrl, setWhatsappUrl] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleRatingChange = (nextRating) => {
    setRating(nextRating);
    setErrors((currentErrors) => ({ ...currentErrors, rating: "" }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = {};

    if (name.trim().length < 2) nextErrors.name = "Please enter your name.";
    if (rating < 1) nextErrors.rating = "Choose a star rating.";
    if (review.trim().length < 10) {
      nextErrors.review = "Please write at least 10 characters.";
    }

    setErrors(nextErrors);
    setSubmitError("");
    setWhatsappUrl("");
    if (Object.keys(nextErrors).length > 0) return;

    setIsSubmitting(true);
    try {
      const message = [
        createWhatsAppMessage("I've submitted a review for the website."),
        `Name: ${name.trim()}`,
        `Rating: ${rating}/5`,
        `Review: ${review.trim()}`,
      ].join("\n");
      const nextWhatsappUrl = buildWhatsAppUrl(message);
      await api.submitReview({
        name: name.trim(),
        rating,
        comment: review.trim(),
      });
      setWhatsappUrl(nextWhatsappUrl);
    } catch (error) {
      setSubmitError(error.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (whatsappUrl) {
    return (
      <div className="review-form" aria-live="polite" role="status">
        <p className="review-follow-up-note">Your review was sent to Orchid for approval. You can also send it directly on WhatsApp.</p>
        <a
          className="button button-whatsapp w-full"
          href={whatsappUrl}
          rel="noopener noreferrer"
          target="_blank"
        >
          Open WhatsApp
        </a>
        <button
          className="button button-dark w-full mt-3"
          onClick={onClose}
          type="button"
        >
          Close
        </button>
      </div>
    );
  }

  return (
    <form className="review-form" noValidate onSubmit={handleSubmit}>
      <div className="review-form-field">
        <label htmlFor="reviewer-name">Your name</label>
        <input
          aria-describedby={errors.name ? "reviewer-name-error" : undefined}
          aria-invalid={Boolean(errors.name)}
          autoComplete="name"
          id="reviewer-name"
          onChange={(event) => setName(event.target.value)}
          value={name}
        />
        {errors.name && <span className="field-error" id="reviewer-name-error">{errors.name}</span>}
      </div>
      <div className="review-form-field">
        <span
          aria-describedby={errors.rating ? "review-rating-error" : undefined}
          className="review-form-label"
          id="review-rating-label"
        >
          Your rating
        </span>
        <StarRating
          interactive
          describedBy={errors.rating ? "review-rating-error" : undefined}
          label="Choose a rating"
          onChange={handleRatingChange}
          rating={rating}
        />
        {errors.rating && (
          <span className="field-error" id="review-rating-error">
            {errors.rating}
          </span>
        )}
      </div>
      <div className="review-form-field">
        <label htmlFor="review-text">Your review</label>
        <textarea
          aria-describedby={errors.review ? "review-text-error" : undefined}
          aria-invalid={Boolean(errors.review)}
          id="review-text"
          maxLength={1000}
          onChange={(event) => setReview(event.target.value)}
          rows={5}
          value={review}
        />
        {errors.review && <span className="field-error" id="review-text-error">{errors.review}</span>}
      </div>
      <p className="review-follow-up-note">
        Your review goes to Orchid for approval before it appears on the website. You can also send it via WhatsApp.
      </p>
      {submitError && <p className="form-submit-error" role="alert">{submitError}</p>}
      <button className="button button-dark w-full" disabled={isSubmitting} type="submit">
        {isSubmitting ? "Sending review..." : "Send Review"}
      </button>
    </form>
  );
}

export default ReviewForm;