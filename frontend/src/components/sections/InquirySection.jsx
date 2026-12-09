import InquiryForm from "../forms/InquiryForm.jsx";

function InquirySection() {
  return (
    <section
      aria-labelledby="inquiry-heading"
      className="inquiry-section"
      id="inquiry"
    >
      <div className="mx-auto max-w-[90rem] px-5 py-16 sm:px-8 sm:py-24 lg:px-12">
        <div className="inquiry-intro">
          <p className="eyebrow text-[#f6f0e7]/75">
            Tell us what you’re dreaming of
          </p>
          <h2
            className="mt-4 font-display text-5xl font-light leading-[0.98] text-[#f6f0e7] sm:text-6xl"
            id="inquiry-heading"
          >
            Let’s make it meaningful.
          </h2>
          <p className="mt-5 max-w-lg text-sm leading-7 text-[#f6f0e7]/75">
            Share a few details and we’ll help you bring your flowers and event
            styling together. [EDIT]
          </p>
        </div>
        <InquiryForm />
      </div>
    </section>
  );
}

export default InquirySection;