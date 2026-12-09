const kshFormatter = new Intl.NumberFormat("en-KE", {
  maximumFractionDigits: 2,
  minimumFractionDigits: 0,
});

export function formatCurrency(amount) {
  const numericAmount = Number(amount);

  if (!Number.isFinite(numericAmount)) {
    throw new TypeError("Currency amount must be a finite number.");
  }

  return `KSh ${kshFormatter.format(numericAmount)}`;
}