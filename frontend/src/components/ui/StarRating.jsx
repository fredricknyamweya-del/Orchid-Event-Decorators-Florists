function StarRating({
  rating,
  label,
  describedBy,
  onChange,
  interactive = false,
}) {
  const stars = [1, 2, 3, 4, 5];

  if (interactive) {
    return (
      <div
        aria-label={label ?? "Choose a rating"}
        aria-describedby={describedBy}
        className="star-rating-input"
        role="group"
      >
        {stars.map((star) => (
          <button
            aria-label={`${star} ${star === 1 ? "star" : "stars"}`}
            aria-pressed={rating === star}
            className={`star-rating-button ${star <= rating ? "star-filled" : ""}`}
            key={star}
            onClick={() => onChange(star)}
            type="button"
          >
            ★
          </button>
        ))}
      </div>
    );
  }

  return (
    <span
      aria-label={label ?? `${rating} out of 5 stars`}
      className="star-rating-display"
      role="img"
    >
      {stars.map((star) => (
        <span
          aria-hidden="true"
          className={star <= rating ? "star-filled" : "star-empty"}
          key={star}
        >
          ★
        </span>
      ))}
    </span>
  );
}

export default StarRating;