import { useMemo, useRef, useState } from "react";
import { api, DEMO_AUTH_ENABLED, productImageUrl } from "../../api.js";
import { useProducts } from "../../context/ProductsContext.jsx";
import { formatCurrency } from "../../utils/currency.js";

const emptyProduct = {
  id: "",
  name: "",
  category: "bouquet",
  price: "",
  image: "",
  description: "",
  includes: [],
};

function slugify(value) {
  return value
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

function validateProduct(product) {
  const errors = {};
  const id = product.id.trim();
  const name = product.name.trim();
  const image = product.image.trim();
  const description = product.description.trim();
  const price = Number(product.price);

  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id) || id.length < 2 || id.length > 80) {
    errors.id = "Use a lowercase slug with 2-80 characters.";
  } else if (id === "images") {
    errors.id = '"images" is reserved.';
  }
  if (name.length < 2 || name.length > 120) errors.name = "Use 2-120 characters.";
  if (product.category !== "bouquet" && product.category !== "package") {
    errors.category = "Choose bouquet or package.";
  }
  if (!String(product.price).trim() || !Number.isInteger(price) || price < 0 || price > 10_000_000) {
    errors.price = "Enter a whole number from 0 to 10,000,000.";
  }
  if (image.length < 1 || image.length > 500) errors.image = "An image path of 1-500 characters is required.";
  if (description.length < 2 || description.length > 500) {
    errors.description = "Use 2-500 characters.";
  }
  if (product.category === "package") {
    if (product.includes.length > 12) errors.includes = "Add no more than 12 items.";
    else if (product.includes.some((item) => !item.trim() || item.trim().length > 120)) {
      errors.includes = "Each item must contain 1-120 non-whitespace characters.";
    }
  }
  return errors;
}

function ProductsPage() {
  const { products, refreshProducts } = useProducts();
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [editingProduct, setEditingProduct] = useState(null);
  const [editingExisting, setEditingExisting] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const fileInput = useRef(null);
  const previewOnly = DEMO_AUTH_ENABLED;

  const visibleProducts = useMemo(() => products.filter((product) => {
    const matchesCategory = category === "all" || product.category === category;
    const matchesSearch = `${product.name} ${product.description}`.toLowerCase().includes(search.toLowerCase());
    return matchesCategory && matchesSearch;
  }), [category, products, search]);

  const bouquetCount = products.filter((product) => product.category === "bouquet").length;
  const packageCount = products.filter((product) => product.category === "package").length;
  const averagePrice = products.length
    ? Math.round(products.reduce((sum, product) => sum + Number(product.price), 0) / products.length)
    : 0;

  function startCreate() {
    setError("");
    setFieldErrors({});
    setNotice("");
    setEditingExisting(false);
    setEditingProduct({ ...emptyProduct });
  }

  function startEdit(product) {
    setError("");
    setFieldErrors({});
    setNotice("");
    setEditingExisting(true);
    setEditingProduct({ ...product, includes: product.includes || [] });
  }

  async function handleImageUpload(event) {
    window.dispatchEvent(new CustomEvent("orchid-admin-file-picker", { detail: { open: false } }));
    if (previewOnly || saving || deletingId) return;
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setError("");
    setUploading(true);
    try {
      const result = await api.uploadImage(file);
      setEditingProduct((current) => ({ ...current, image: result.image }));
    } catch (uploadError) {
      setError(uploadError.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleSave(event) {
    event.preventDefault();
    setError("");
    setFieldErrors({});
    const product = {
      ...editingProduct,
      id: editingProduct.id || slugify(editingProduct.name),
      price: Number(editingProduct.price),
      name: editingProduct.name.trim(),
      image: editingProduct.image.trim(),
      description: editingProduct.description.trim(),
      includes: editingProduct.category === "package" ? editingProduct.includes : null,
    };
    const validationErrors = validateProduct(product);
    if (Object.keys(validationErrors).length > 0) {
      setFieldErrors(validationErrors);
      setError("Please fix the highlighted fields.");
      return;
    }
    if (previewOnly || saving || uploading || deletingId) return;
    setSaving(true);
    try {
      if (editingExisting) {
        await api.updateProduct(product.id, product);
        setNotice("Product details saved.");
      } else {
        await api.createProduct(product);
        setNotice("Product added to your catalogue.");
      }
      await refreshProducts();
      setEditingProduct(null);
    } catch (saveError) {
      setError(saveError.message);
      setFieldErrors(Object.fromEntries(
        (saveError.fieldErrors || []).map(({ field, message }) => [
          field.startsWith("includes[") ? "includes" : field,
          message,
        ]),
      ));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(product) {
    if (previewOnly || saving || uploading || deletingId) return;
    if (!window.confirm(`Remove "${product.name}" from the catalogue?`)) return;
    setError("");
    setFieldErrors({});
    setNotice("");
    setDeletingId(product.id);
    try {
      await api.deleteProduct(product.id);
      await refreshProducts();
      setNotice(`${product.name} was removed.`);
    } catch (deleteError) {
      setError(deleteError.message);
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <section className="admin-content">
      <div className="admin-page-heading">
        <div><div className="admin-overline">YOUR FLOWER STUDIO</div><h1>Good things, growing.</h1><p>Keep your shop current. Every change here updates the customer catalogue.</p></div>
        <button className="admin-primary-button admin-add-button" disabled={previewOnly || saving || uploading || Boolean(deletingId)} onClick={startCreate} type="button"><span aria-hidden="true">+</span> Add a product</button>
      </div>

      {(error || notice) && <div aria-live="polite" className={`admin-alert ${notice && !error ? "admin-success" : ""}`} role={error ? "alert" : "status"}>{error || notice}</div>}
      {previewOnly && <div className="admin-alert" role="note">Preview only: changes are not saved.</div>}

      <div className="admin-stat-grid">
        <article className="admin-stat-card"><span>LIVE PRODUCTS</span><strong>{products.length.toString().padStart(2, "0")}</strong><small>In your customer catalogue</small></article>
        <article className="admin-stat-card"><span>BOUQUETS</span><strong>{bouquetCount.toString().padStart(2, "0")}</strong><small>Hand-tied arrangements</small></article>
        <article className="admin-stat-card"><span>GIFT PACKAGES</span><strong>{packageCount.toString().padStart(2, "0")}</strong><small>Ready-to-gift collections</small></article>
        <article className="admin-stat-card"><span>AVERAGE PRICE</span><strong>{formatCurrency(averagePrice)}</strong><small>Across all listed products</small></article>
      </div>

      <div className="admin-catalog-panel">
        <div className="admin-catalog-heading">
          <div><span className="admin-overline">THE SHOP</span><h2>Product catalogue <span>{products.length}</span></h2></div>
          <label className="admin-search"><span aria-hidden="true">⌕</span><input aria-label="Search products" onChange={(event) => setSearch(event.target.value)} placeholder="Search products..." value={search} /></label>
        </div>
        <div aria-label="Filter product category" className="admin-filter-row" role="group">
          {[["all", "All products"], ["bouquet", "Bouquets"], ["package", "Gift packages"]].map(([value, label]) => (
            <button aria-pressed={category === value} className={category === value ? "admin-filter active" : "admin-filter"} key={value} onClick={() => setCategory(value)} type="button">{label}</button>
          ))}
        </div>
        <div className="admin-products-table-wrap">
          <table className="admin-products-table">
            <thead><tr><th>PRODUCT</th><th>CATEGORY</th><th>PRICE</th><th>DESCRIPTION</th><th><span className="sr-only">Actions</span></th></tr></thead>
            <tbody>
              {visibleProducts.map((product) => (
                <tr key={product.id}>
                  <td><div className="admin-product-cell"><img alt={`${product.name} product thumbnail`} width="100" height="100" loading="lazy" decoding="async" src={productImageUrl(product.image)} /><span><strong>{product.name}</strong><small>{product.id}</small></span></div></td>
                  <td><span className="admin-category-pill">{product.category === "bouquet" ? "Bouquet" : "Gift package"}</span></td>
                  <td className="admin-product-price">{formatCurrency(product.price)}</td>
                  <td className="admin-product-description">{product.description}</td>
                  <td><div className="admin-row-actions"><button aria-label={`Edit ${product.name}`} disabled={previewOnly || saving || uploading || Boolean(deletingId)} onClick={() => startEdit(product)} type="button">Edit</button><button aria-label={deletingId === product.id ? `Removing ${product.name}` : `Delete ${product.name}`} disabled={previewOnly || saving || uploading || Boolean(deletingId)} onClick={() => handleDelete(product)} type="button">{deletingId === product.id ? "Removing..." : "Remove"}</button></div></td>
                </tr>
              ))}
              {visibleProducts.length === 0 && <tr><td className="admin-empty-row" colSpan="5">No products match your search. Try another name or add a new product.</td></tr>}
            </tbody>
          </table>
        </div>
        <div className="admin-table-footer"><span>Showing {visibleProducts.length} of {products.length} products</span><span>Prices in Kenyan Shillings (KSh)</span></div>
      </div>

      {editingProduct && (
        <div className="admin-modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget && !saving && !uploading && !deletingId) setEditingProduct(null); }}>
          <section aria-labelledby="product-editor-title" aria-modal="true" className="admin-editor-modal" role="dialog">
            <div className="admin-editor-header"><div><span className="admin-overline">{editingExisting ? "EDIT LISTING" : "NEW LISTING"}</span><h2 id="product-editor-title">{editingExisting ? "Update product" : "Add a product"}</h2></div><button aria-label="Close editor" className="admin-editor-close" disabled={saving || uploading || Boolean(deletingId)} onClick={() => setEditingProduct(null)} type="button">×</button></div>
            <form className="admin-product-form" onSubmit={handleSave}>
              <div className="admin-image-upload">
                {editingProduct.image ? <img alt={`${editingProduct.name || "Product"} preview`} width="800" height="1000" loading="lazy" decoding="async" src={productImageUrl(editingProduct.image)} /> : <div className="admin-image-placeholder"><span aria-hidden="true">✿</span><small>Product image preview</small></div>}
                <div><strong>Product photograph</strong><small>JPEG, PNG, WebP or GIF · max 5 MB</small><button className="admin-upload-button" disabled={previewOnly || uploading || saving || Boolean(deletingId)} onClick={() => {
                  if (!fileInput.current) return;
                  window.dispatchEvent(new CustomEvent("orchid-admin-file-picker", { detail: { open: true } }));
                  fileInput.current.click();
                }} type="button">{uploading ? "Uploading..." : "Choose an image"}</button><input accept="image/jpeg,image/png,image/webp,image/gif" aria-label="Upload product image" className="sr-only" disabled={previewOnly || uploading || saving || Boolean(deletingId)} onCancel={() => window.dispatchEvent(new CustomEvent("orchid-admin-file-picker", { detail: { open: false } }))} onChange={handleImageUpload} ref={fileInput} type="file" />{fieldErrors.image && <small className="admin-field-error" role="alert">{fieldErrors.image}</small>}</div>
              </div>
              <label htmlFor="product-name">Product name<input aria-describedby={fieldErrors.name ? "product-name-error" : undefined} aria-invalid={Boolean(fieldErrors.name || fieldErrors.id)} autoFocus id="product-name" maxLength="120" onChange={(event) => setEditingProduct({ ...editingProduct, name: event.target.value, id: editingExisting ? editingProduct.id : slugify(event.target.value) })} placeholder="e.g. Garden Rose Bouquet" required value={editingProduct.name} />{fieldErrors.id && <small className="admin-field-error" role="alert">{fieldErrors.id}</small>}{fieldErrors.name && <small className="admin-field-error" id="product-name-error" role="alert">{fieldErrors.name}</small>}</label>
              <div className="admin-form-columns">
                <label htmlFor="product-category">Category<select aria-describedby={fieldErrors.category ? "product-category-error" : undefined} aria-invalid={Boolean(fieldErrors.category)} id="product-category" onChange={(event) => setEditingProduct({ ...editingProduct, category: event.target.value })} value={editingProduct.category}><option value="bouquet">Bouquet</option><option value="package">Gift package</option></select>{fieldErrors.category && <small className="admin-field-error" id="product-category-error" role="alert">{fieldErrors.category}</small>}</label>
                <label htmlFor="product-price">Price (KSh)<input aria-describedby={fieldErrors.price ? "product-price-error" : undefined} aria-invalid={Boolean(fieldErrors.price)} id="product-price" max="10000000" min="0" onChange={(event) => setEditingProduct({ ...editingProduct, price: event.target.value })} placeholder="4500" required step="1" type="number" value={editingProduct.price} />{fieldErrors.price && <small className="admin-field-error" id="product-price-error" role="alert">{fieldErrors.price}</small>}</label>
              </div>
              <label htmlFor="product-description">Description<textarea aria-describedby={fieldErrors.description ? "product-description-error" : undefined} aria-invalid={Boolean(fieldErrors.description)} id="product-description" maxLength="500" onChange={(event) => setEditingProduct({ ...editingProduct, description: event.target.value })} placeholder="Describe the flowers and the feeling they bring..." required rows="3" value={editingProduct.description} />{fieldErrors.description && <small className="admin-field-error" id="product-description-error" role="alert">{fieldErrors.description}</small>}</label>
              {editingProduct.category === "package" && <label htmlFor="product-includes">What's included<textarea aria-describedby={fieldErrors.includes ? "product-includes-error" : undefined} aria-invalid={Boolean(fieldErrors.includes)} id="product-includes" onChange={(event) => setEditingProduct({ ...editingProduct, includes: event.target.value.split("\n").map((item) => item.trim()).filter(Boolean) })} placeholder={"Signature bouquet\nHandwritten message card"} rows="3" value={editingProduct.includes.join("\n")} />{fieldErrors.includes && <small className="admin-field-error" id="product-includes-error" role="alert">{fieldErrors.includes}</small>}</label>}
              {!editingProduct.image && <p className="admin-form-hint">Add a photograph before publishing this product.</p>}
              {error && <p className="admin-alert" role="alert">{error}</p>}
              <div className="admin-editor-actions"><button className="admin-cancel-button" disabled={saving || uploading || Boolean(deletingId)} onClick={() => setEditingProduct(null)} type="button">Cancel</button><button className="admin-primary-button" disabled={previewOnly || saving || uploading || Boolean(deletingId)} type="submit">{saving ? "Saving..." : "Save product"}</button></div>
            </form>
          </section>
        </div>
      )}
    </section>
  );
}

export default ProductsPage;