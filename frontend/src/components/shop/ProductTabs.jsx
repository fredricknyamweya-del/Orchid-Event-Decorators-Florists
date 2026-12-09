function ProductTabs({ activeTab, onChange }) {
  const tabs = [
    { id: "bouquets", label: "Bouquets" },
    { id: "packages", label: "Gift Packages" },
  ];

  const handleKeyDown = (event) => {
    const activeIndex = tabs.findIndex((tab) => tab.id === activeTab);
    let nextIndex = activeIndex;

    if (event.key === "ArrowRight") {
      nextIndex = (activeIndex + 1) % tabs.length;
    } else if (event.key === "ArrowLeft") {
      nextIndex = (activeIndex - 1 + tabs.length) % tabs.length;
    } else if (event.key === "Home") {
      nextIndex = 0;
    } else if (event.key === "End") {
      nextIndex = tabs.length - 1;
    } else {
      return;
    }

    event.preventDefault();
    const nextTab = tabs[nextIndex];
    event.currentTarget
      .querySelector(`#products-tab-${nextTab.id}`)
      ?.focus();
    onChange(nextTab.id);
  };

  return (
    <div
      aria-label="Shop categories"
      className="product-tabs"
      onKeyDown={handleKeyDown}
      role="tablist"
    >
      {tabs.map(({ id, label }) => (
        <button
          aria-controls={`products-panel-${id}`}
          aria-selected={activeTab === id}
          className={`product-tab ${activeTab === id ? "product-tab-active" : ""}`}
          id={`products-tab-${id}`}
          key={id}
          onClick={() => onChange(id)}
          role="tab"
          type="button"
        >
          {label}
        </button>
      ))}
    </div>
  );
}

export default ProductTabs;