/** @vitest-environment jsdom */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App.jsx";

const apiMocks = vi.hoisted(() => ({
  login: vi.fn(),
  logout: vi.fn(),
  currentAdmin: vi.fn(),
  products: vi.fn(),
  createProduct: vi.fn(),
  updateProduct: vi.fn(),
  deleteProduct: vi.fn(),
  uploadImage: vi.fn(),
}));

vi.mock("../api.js", () => ({
  api: apiMocks,
  API_BASE_URL: "http://localhost:8000",
  DEMO_AUTH_ENABLED: false,
  SESSION_EXPIRED_EVENT: "orchid-admin-session-expired",
  productImageUrl: (path) => path,
}));

const liveProduct = {
  id: "live-bouquet",
  name: "Live Bouquet",
  category: "bouquet",
  price: 2500,
  image: "/uploads/live.jpg",
  description: "A lovely live bouquet.",
  includes: null,
};

function renderAdmin() {
  return render(
    <MemoryRouter initialEntries={["/admin"]}>
      <App />
    </MemoryRouter>,
  );
}

async function openCreateForm() {
  fireEvent.click(await screen.findByRole("button", { name: /add a product/i }));
  fireEvent.change(screen.getByLabelText("Product name"), { target: { value: "Garden Rose" } });
  fireEvent.change(screen.getByLabelText("Price (KSh)"), { target: { value: "4500" } });
  fireEvent.change(screen.getByLabelText("Description"), { target: { value: "A garden rose arrangement." } });
  const file = new File(["photo"], "garden.jpg", { type: "image/jpeg" });
  fireEvent.change(screen.getByLabelText("Upload product image"), { target: { files: [file] } });
  await waitFor(() => expect(apiMocks.uploadImage).toHaveBeenCalledWith(file));
  await waitFor(() => expect(screen.getByRole("button", { name: "Save product" })).toBeEnabled());
  return file;
}

beforeEach(() => {
  window.sessionStorage.clear();
  apiMocks.logout.mockReset().mockResolvedValue({ ok: true });
  apiMocks.currentAdmin.mockResolvedValue({ email: "admin@example.com" });
  apiMocks.products.mockResolvedValue([liveProduct]);
  apiMocks.createProduct.mockReset().mockResolvedValue(liveProduct);
  apiMocks.updateProduct.mockReset().mockResolvedValue(liveProduct);
  apiMocks.deleteProduct.mockReset().mockResolvedValue(null);
  apiMocks.uploadImage.mockReset().mockResolvedValue({ image: "/uploads/garden.jpg" });
});

afterEach(() => {
  cleanup();
  window.sessionStorage.clear();
  vi.restoreAllMocks();
});

describe("admin catalogue manager", () => {
  it("opens account navigation from the signed-in email and signs out", async () => {
    renderAdmin();
    fireEvent.click(await screen.findByRole("button", { name: /admin@example.com/i }));

    expect(screen.getByRole("complementary", { name: "Account navigation" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Reviews" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /sign out/i }));

    await waitFor(() => expect(apiMocks.logout).toHaveBeenCalledOnce());
    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
  });

  it("creates products with validated, normalized fields and uploads an image", async () => {
    apiMocks.products.mockResolvedValue([]);
    renderAdmin();
    await openCreateForm();
    fireEvent.click(screen.getByRole("button", { name: "Save product" }));

    await waitFor(() => expect(apiMocks.createProduct).toHaveBeenCalledOnce());
    expect(apiMocks.createProduct).toHaveBeenCalledWith({
      id: "garden-rose",
      name: "Garden Rose",
      category: "bouquet",
      price: 4500,
      image: "/uploads/garden.jpg",
      description: "A garden rose arrangement.",
      includes: null,
    });
    expect(apiMocks.uploadImage).toHaveBeenCalledOnce();
  });

  it("shows server 409 and 422 errors without losing the editor", async () => {
    const conflict = Object.assign(new Error("That id already exists."), { status: 409, fieldErrors: [] });
    apiMocks.createProduct.mockRejectedValueOnce(conflict);
    renderAdmin();
    await openCreateForm();
    fireEvent.click(screen.getByRole("button", { name: "Save product" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("That id already exists.");
    expect(screen.getByRole("dialog")).toBeInTheDocument();

    cleanup();
    apiMocks.products.mockResolvedValue([]);
    const validation = Object.assign(new Error("Please fix the highlighted fields."), {
      status: 422,
      fieldErrors: [{ field: "price", message: "Must be an integer." }],
    });
    apiMocks.createProduct.mockRejectedValueOnce(validation);
    renderAdmin();
    await openCreateForm();
    fireEvent.click(screen.getByRole("button", { name: "Save product" }));
    expect(await screen.findByText("Must be an integer.")).toBeInTheDocument();
    expect(screen.getByLabelText("Price (KSh)")).toHaveAttribute("aria-invalid", "true");
  });

  it("updates and deletes a product through their matching API calls", async () => {
    apiMocks.products
      .mockResolvedValueOnce([liveProduct])
      .mockResolvedValueOnce([liveProduct]);
    renderAdmin();
    fireEvent.click(await screen.findByRole("button", { name: "Edit Live Bouquet" }));
    fireEvent.change(screen.getByLabelText("Price (KSh)"), { target: { value: "3000" } });
    fireEvent.click(screen.getByRole("button", { name: "Save product" }));

    await waitFor(() => expect(apiMocks.updateProduct).toHaveBeenCalledWith("live-bouquet", {
      ...liveProduct,
      price: 3000,
    }));

    vi.spyOn(window, "confirm").mockReturnValue(true);
    fireEvent.click(await screen.findByRole("button", { name: "Delete Live Bouquet" }));
    await waitFor(() => expect(apiMocks.deleteProduct).toHaveBeenCalledWith("live-bouquet"));
  });
});
