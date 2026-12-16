import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { CartProvider } from "../../context/CartContext.jsx";
import { ThemeProvider } from "../../context/ThemeContext.jsx";

export function renderWithProviders(
  ui,
  { route = "/", initialCart, ...renderOptions } = {},
) {
  window.localStorage.clear();
  if (initialCart !== undefined) {
    window.localStorage.setItem(
      "orchid-florist-cart",
      JSON.stringify({ items: initialCart }),
    );
  }

  function Wrapper({ children }) {
    return (
      <MemoryRouter initialEntries={[route]}>
        <ThemeProvider>
          <CartProvider>{children}</CartProvider>
        </ThemeProvider>
      </MemoryRouter>
    );
  }

  return render(ui, { wrapper: Wrapper, ...renderOptions });
}