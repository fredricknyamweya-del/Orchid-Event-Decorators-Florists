/** @vitest-environment jsdom */
import { afterEach, describe, expect, it } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import AdminLogin from "../pages/admin/AdminLogin.jsx";

afterEach(() => {
  window.sessionStorage.clear();
});

describe("AdminLogin", () => {
  it("creates a local demo session without calling the backend", async () => {
    render(
      <MemoryRouter initialEntries={["/admin/login"]}>
        <AdminLogin />
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText("Email address"), {
      target: { value: "Studio@orchid.co.ke" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "temporary-demo-password" },
    });
    fireEvent.click(screen.getByRole("button", { name: /sign in to dashboard/i }));

    await waitFor(() => {
      expect(window.sessionStorage.getItem("orchid-admin-token")).toBe(
        "orchid-demo:studio%40orchid.co.ke",
      );
    });
    expect(
      screen.getByText(/not secure for production/i),
    ).toBeInTheDocument();
  });
});
