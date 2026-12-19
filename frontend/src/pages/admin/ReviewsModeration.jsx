import { useEffect, useMemo, useState } from "react";
import { api, DEMO_AUTH_ENABLED, DEMO_TOKEN_PREFIX, TOKEN_KEY } from "../../api.js";
import StarRating from "../../components/ui/StarRating.jsx";

const statusLabels = {
	pending: "Pending",
	approved: "Published",
	rejected: "Rejected",
};

function ReviewsModeration() {
	const [reviews, setReviews] = useState([]);
	const [statusFilter, setStatusFilter] = useState("pending");
	const [isLoading, setIsLoading] = useState(true);
	const [savingId, setSavingId] = useState(null);
	const [error, setError] = useState("");
	const [notice, setNotice] = useState("");
	const previewOnly = DEMO_AUTH_ENABLED &&
		window.sessionStorage.getItem(TOKEN_KEY)?.startsWith(DEMO_TOKEN_PREFIX);

	useEffect(() => {
		if (previewOnly) {
			setIsLoading(false);
			return undefined;
		}
		const controller = new AbortController();
		api.adminReviews({ signal: controller.signal })
			.then(setReviews)
			.catch((loadError) => {
				if (!controller.signal.aborted) setError(loadError.message);
			})
			.finally(() => {
				if (!controller.signal.aborted) setIsLoading(false);
			});
		return () => controller.abort();
	}, [previewOnly]);

	const visibleReviews = useMemo(
		() => reviews.filter((review) => statusFilter === "all" || review.status === statusFilter),
		[reviews, statusFilter],
	);
	const pendingCount = reviews.filter((review) => review.status === "pending").length;

	async function moderate(review, status) {
		if (previewOnly || savingId) return;
		setError("");
		setNotice("");
		setSavingId(review.id);
		try {
			const updated = await api.moderateReview(review.id, status);
			setReviews((current) => current.map((item) => item.id === review.id ? updated : item));
			setNotice(status === "approved" ? "Review published on the storefront." : "Review rejected.");
		} catch (moderationError) {
			setError(moderationError.message);
		} finally {
			setSavingId(null);
		}
	}

	return (
		<section className="admin-content">
			<div className="admin-page-heading">
				<div>
					<div className="admin-overline">CUSTOMER FEEDBACK</div>
					<h1>Review moderation</h1>
					<p>Approve reviews to publish them on the storefront.</p>
				</div>
			</div>

			{(error || notice) && <div aria-live="polite" className={`admin-alert ${notice && !error ? "admin-success" : ""}`} role={error ? "alert" : "status"}>{error || notice}</div>}
			{previewOnly && <div className="admin-alert" role="note">Preview only: reviews cannot be moderated.</div>}

			<div className="admin-stat-grid">
				<article className="admin-stat-card"><span>AWAITING REVIEW</span><strong>{pendingCount.toString().padStart(2, "0")}</strong><small>Private until approved</small></article>
				<article className="admin-stat-card"><span>PUBLISHED</span><strong>{reviews.filter((review) => review.status === "approved").length.toString().padStart(2, "0")}</strong><small>Visible on the storefront</small></article>
				<article className="admin-stat-card"><span>REJECTED</span><strong>{reviews.filter((review) => review.status === "rejected").length.toString().padStart(2, "0")}</strong><small>Not shown publicly</small></article>
				<article className="admin-stat-card"><span>TOTAL SUBMISSIONS</span><strong>{reviews.length.toString().padStart(2, "0")}</strong><small>Customer-submitted reviews</small></article>
			</div>

			<div className="admin-catalog-panel">
				<div className="admin-catalog-heading">
					<div><span className="admin-overline">CUSTOMER VOICES</span><h2>Reviews <span>{visibleReviews.length}</span></h2></div>
				</div>
				<div aria-label="Filter reviews by status" className="admin-filter-row" role="group">
					{[["pending", "Pending"], ["approved", "Published"], ["rejected", "Rejected"], ["all", "All"]].map(([value, label]) => (
						<button aria-pressed={statusFilter === value} className={statusFilter === value ? "admin-filter active" : "admin-filter"} key={value} onClick={() => setStatusFilter(value)} type="button">{label}</button>
					))}
				</div>
				<div className="admin-products-table-wrap">
					<table className="admin-products-table admin-reviews-table">
						<thead><tr><th>REVIEWER</th><th>RATING</th><th>REVIEW</th><th>STATUS</th><th><span className="sr-only">Actions</span></th></tr></thead>
						<tbody>
							{visibleReviews.map((review) => (
								<tr key={review.id}>
									<td><strong>{review.name}</strong><small className="admin-review-date">{new Date(review.created_at).toLocaleDateString()}</small></td>
									<td><StarRating rating={review.rating} /></td>
									<td className="admin-review-copy">{review.text}</td>
									<td><span className={`admin-review-status status-${review.status}`}>{statusLabels[review.status]}</span></td>
									<td>
										<div className="admin-row-actions">
											{review.status !== "approved" && <button aria-label={`Approve review by ${review.name}`} disabled={previewOnly || savingId === review.id || Boolean(savingId)} onClick={() => moderate(review, "approved")} type="button">{savingId === review.id ? "Saving..." : "Approve"}</button>}
											{review.status !== "rejected" && <button aria-label={`Reject review by ${review.name}`} disabled={previewOnly || savingId === review.id || Boolean(savingId)} onClick={() => moderate(review, "rejected")} type="button">Reject</button>}
										</div>
									</td>
								</tr>
							))}
							{!isLoading && visibleReviews.length === 0 && <tr><td className="admin-empty-row" colSpan="5">No {statusFilter === "all" ? "reviews" : `${statusFilter} reviews`} yet.</td></tr>}
							{isLoading && <tr><td className="admin-empty-row" colSpan="5">Loading reviews...</td></tr>}
						</tbody>
					</table>
				</div>
				<div className="admin-table-footer"><span>Showing {visibleReviews.length} of {reviews.length} submissions</span><span>Only published reviews appear publicly</span></div>
			</div>
		</section>
	);
}

export default ReviewsModeration;
