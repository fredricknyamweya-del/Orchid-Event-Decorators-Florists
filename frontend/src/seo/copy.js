import { SITE_NAME } from "../data/business.js";

// [EDIT: proposed home title; approve before launch.]
export const HOME_TITLE = `Florist & Event Decor in Nairobi | ${SITE_NAME}`;

// [EDIT: proposed home description; approve before launch.]
export const HOME_DESCRIPTION =
  "Same-day flower delivery, bouquets, gift packages and event decor in Nairobi. Weddings, birthdays, AGMs and more. Order on WhatsApp.";

// [EDIT: proposed not-found title and description; approve before launch.]
export const NOT_FOUND_TITLE = `Page not found | ${SITE_NAME}`;
export const NOT_FOUND_DESCRIPTION = "This page could not be found.";

// [EDIT: admin metadata is noindex; approve wording if it should be retained.]
export const ADMIN_TITLE = `${SITE_NAME} Admin`;
export const ADMIN_DESCRIPTION = `${SITE_NAME} administration`;

// [EDIT: proposed product and service title patterns; approve before launch.]
export function productTitle(name) {
  const suffix = ` | Flowers in Nairobi | ${SITE_NAME}`;
  const availableNameLength = Math.max(1, 60 - suffix.length);
  return `${name.slice(0, availableNameLength).trimEnd()}${suffix}`;
}

export function serviceTitle(name) {
  const suffix = ` in Nairobi | ${SITE_NAME}`;
  const availableNameLength = Math.max(1, 60 - suffix.length);
  return `${name.slice(0, availableNameLength).trimEnd()}${suffix}`;
}