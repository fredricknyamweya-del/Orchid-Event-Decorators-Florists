const assurances = [
  { number: "01", label: "Same-day delivery" },
  { number: "02", label: "Order via WhatsApp" },
  { number: "03", label: "Handmade in Nairobi" },
];

function TrustStrip() {
  return (
    <section aria-label="Why choose Orchid" className="trust-strip">
      {assurances.map(({ number, label }) => (
        <div className="trust-item" key={number}>
          <span aria-hidden="true" className="trust-number">
            {number}
          </span>
          <p>{label}</p>
        </div>
      ))}
    </section>
  );
}

export default TrustStrip;