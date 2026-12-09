export function getSameDayCutoffMessage(now = new Date()) {
  const hourPart = new Intl.DateTimeFormat("en-GB", {
    hour: "numeric",
    hourCycle: "h23",
    timeZone: "Africa/Nairobi",
  })
    .formatToParts(now)
    .find((part) => part.type === "hour");
  const nairobiHour = Number(hourPart?.value);

  if (!Number.isInteger(nairobiHour)) {
    throw new Error("Unable to determine the current Africa/Nairobi time.");
  }

  return nairobiHour < 12
    ? "Order before 12 noon Nairobi time for same-day delivery."
    : "Today's same-day cut-off has passed. Contact us to confirm delivery timing.";
}