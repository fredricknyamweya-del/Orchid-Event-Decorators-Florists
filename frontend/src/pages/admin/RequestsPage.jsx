import { useEffect, useMemo, useState } from "react";
import { api, DEMO_AUTH_ENABLED } from "../../api.js";
import { formatCurrency } from "../../utils/currency.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { createWhatsAppMessage } from "../../data/business.js";

const inquiryNextStatus = {
  new: ["contacted", "closed"],
  contacted: ["closed"],
  closed: [],
};
const orderNextStatus = {
  new: ["confirmed", "cancelled"],
  confirmed: ["delivered", "cancelled"],
  delivered: [],
  cancelled: [],
};
const statusNames = {
  new: "New",
  contacted: "Contacted",
  closed: "Closed",
  confirmed: "Confirmed",
  delivered: "Delivered",
  cancelled: "Cancelled",
};

function RequestsPage() {
  const [view, setView] = useState("inquiries");
  const [inquiries, setInquiries] = useState([]);
  const [orders, setOrders] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [savingKey, setSavingKey] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const previewOnly = DEMO_AUTH_ENABLED;

  useEffect(() => {
    if (previewOnly) {
      setIsLoading(false);
      return undefined;
    }
    const controller = new AbortController();
    Promise.all([
      api.adminInquiries({ signal: controller.signal }),
      api.adminOrders({ signal: controller.signal }),
    ])
      .then(([inquiryRecords, orderRecords]) => {
        setInquiries(inquiryRecords);
        setOrders(orderRecords);
      })
      .catch((loadError) => {
        if (!controller.signal.aborted) setError(loadError.message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setIsLoading(false);
      });
    return () => controller.abort();
  }, [previewOnly]);

  const records = view === "inquiries" ? inquiries : orders;
  const openCount = useMemo(
    () => inquiries.filter((inquiry) => inquiry.status !== "closed").length,
    [inquiries],
  );
  const newOrderCount = useMemo(
    () => orders.filter((order) => order.status === "new").length,
    [orders],
  );

  async function updateStatus(record, nextStatus) {
    const key = `${view}-${record.id}`;
    if (previewOnly || savingKey) return;
    setSavingKey(key);
    setError("");
    setNotice("");
    try {
      if (view === "inquiries") {
        const updated = await api.updateInquiryStatus(record.id, nextStatus);
        setInquiries((current) => current.map((item) => item.id === record.id ? updated : item));
      } else {
        const updated = await api.updateOrderStatus(record.id, nextStatus);
        setOrders((current) => current.map((item) => item.id === record.id ? updated : item));
      }
      setNotice(`${view === "inquiries" ? "Inquiry" : "Order"} status updated to ${statusNames[nextStatus]}.`);
    } catch (updateError) {
      setError(updateError.message);
    } finally {
      setSavingKey("");
    }
  }

  return (
    <section className="admin-content">
      <div className="admin-page-heading">
        <div>
          <div className="admin-overline">CUSTOMER ACTIVITY</div>
          <h1>Customer requests</h1>
          <p>Follow up on event inquiries and saved order requests.</p>
        </div>
      </div>

      {(error || notice) && <div aria-live="polite" className={`admin-alert ${notice && !error ? "admin-success" : ""}`} role={error ? "alert" : "status"}>{error || notice}</div>}
      {previewOnly && <div className="admin-alert" role="note">Preview only: requests are not available in demo mode.</div>}

      <div className="admin-stat-grid">
        <article className="admin-stat-card"><span>OPEN INQUIRIES</span><strong>{openCount.toString().padStart(2, "0")}</strong><small>Waiting for follow-up</small></article>
        <article className="admin-stat-card"><span>NEW ORDERS</span><strong>{newOrderCount.toString().padStart(2, "0")}</strong><small>Saved order requests</small></article>
        <article className="admin-stat-card"><span>ALL INQUIRIES</span><strong>{inquiries.length.toString().padStart(2, "0")}</strong><small>Customer event briefs</small></article>
        <article className="admin-stat-card"><span>ALL ORDERS</span><strong>{orders.length.toString().padStart(2, "0")}</strong><small>Order history</small></article>
      </div>

      <div className="admin-catalog-panel">
        <div className="admin-catalog-heading">
          <div><span className="admin-overline">SAVED IN THE DATABASE</span><h2>{view === "inquiries" ? "Event inquiries" : "Order requests"} <span>{records.length}</span></h2></div>
        </div>
        <div aria-label="Request type" className="admin-filter-row" role="group">
          <button aria-pressed={view === "inquiries"} className={view === "inquiries" ? "admin-filter active" : "admin-filter"} onClick={() => setView("inquiries")} type="button">Inquiries ({inquiries.length})</button>
          <button aria-pressed={view === "orders"} className={view === "orders" ? "admin-filter active" : "admin-filter"} onClick={() => setView("orders")} type="button">Orders ({orders.length})</button>
        </div>
        <div className="admin-products-table-wrap">
          {view === "inquiries" ? (
            <table className="admin-products-table admin-request-table">
              <thead><tr><th>CUSTOMER</th><th>EVENT</th><th>VENUE & DETAILS</th><th>STATUS</th><th><span className="sr-only">Actions</span></th></tr></thead>
              <tbody>
                {inquiries.map((inquiry) => (
                  <tr key={inquiry.id}>
                    <td><strong>{inquiry.name}</strong><small className="admin-review-date">{inquiry.phone}</small>{inquiry.email && <small className="admin-review-date">{inquiry.email}</small>}{inquiry.phone && <a className="admin-review-date" href={buildWhatsAppUrl(createWhatsAppMessage(`Following up on your ${inquiry.occasion} inquiry.`), inquiry.phone)} rel="noopener noreferrer" target="_blank">Reply on WhatsApp</a>}</td>
                    <td>{inquiry.occasion}<small className="admin-review-date">{inquiry.event_date || "Date not set"}</small></td>
                    <td className="admin-request-copy"><strong>{inquiry.venue}</strong><br />{inquiry.details}{inquiry.preferences && <small className="admin-review-date">{inquiry.preferences}</small>}</td>
                    <td><span className={`admin-review-status status-${inquiry.status === "closed" ? "approved" : "pending"}`}>{statusNames[inquiry.status]}</span></td>
                    <td><div className="admin-row-actions">{inquiryNextStatus[inquiry.status]?.map((status) => <button disabled={Boolean(savingKey)} key={status} onClick={() => updateStatus(inquiry, status)} type="button">{savingKey === `inquiries-${inquiry.id}` ? "Saving..." : statusNames[status]}</button>)}</div></td>
                  </tr>
                ))}
                {!isLoading && inquiries.length === 0 && <tr><td className="admin-empty-row" colSpan="5">No event inquiries have been saved.</td></tr>}
              </tbody>
            </table>
          ) : (
            <table className="admin-products-table admin-request-table">
              <thead><tr><th>ORDER</th><th>CUSTOMER</th><th>ITEMS</th><th>SUBTOTAL</th><th>STATUS</th><th><span className="sr-only">Actions</span></th></tr></thead>
              <tbody>
                {orders.map((order) => (
                  <tr key={order.id}>
                    <td><strong>{order.public_ref}</strong><small className="admin-review-date">{order.delivery_area}</small></td>
                    <td><strong>{order.name}</strong><small className="admin-review-date">{order.phone || "No phone"}</small></td>
                    <td className="admin-request-copy">{order.items.map((item) => `${item.name} × ${item.quantity}`).join(", ")}</td>
                    <td className="admin-product-price">{formatCurrency(order.subtotal)}<small className="admin-review-date">Delivery {order.delivery_fee === null ? "TBC" : formatCurrency(order.delivery_fee)}</small></td>
                    <td><span className={`admin-review-status status-${order.status === "cancelled" ? "rejected" : order.status === "delivered" ? "approved" : "pending"}`}>{statusNames[order.status]}</span></td>
                    <td><div className="admin-row-actions">{orderNextStatus[order.status]?.map((status) => <button disabled={Boolean(savingKey)} key={status} onClick={() => updateStatus(order, status)} type="button">{savingKey === `orders-${order.id}` ? "Saving..." : statusNames[status]}</button>)}</div></td>
                  </tr>
                ))}
                {!isLoading && orders.length === 0 && <tr><td className="admin-empty-row" colSpan="6">No order requests have been saved.</td></tr>}
              </tbody>
            </table>
          )}
          {isLoading && <p className="admin-empty-row">Loading requests...</p>}
        </div>
        <div className="admin-table-footer"><span>Updates are saved immediately</span><span>WhatsApp confirmation remains a separate step</span></div>
      </div>
    </section>
  );
}

export default RequestsPage;