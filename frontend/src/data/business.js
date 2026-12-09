const defaultWhatsAppNumber = "254726794785";

export const business = {
  name: "Orchid Event Planners",
  shortName: "O.E.P",
  nameConfirmation: "[EDIT: confirm the final site name]",
  tagline: "Elegance in Every Event: Your Imagination, Our Creation",
  owner: "Faith Mwangi, Certified Florist, Event and Wedding Planner",
  description:
    "We specialize in turning ordinary moments into extraordinary memories. With a passion for creativity and an unwavering commitment to excellence, we bring your visions to life through a myriad of services that transform any occasion into a captivating experience.",
  closingLine:
    "Every event is a unique expression of your vision. Let us be your partner in creating moments that will be cherished for a lifetime.",
  brand: {
    colors: "deep burgundy and soft pink",
    logo: "orchid logo with a script wordmark",
  },
  phones: [
    {
      local: "0726 794 785",
      international: "+254726794785",
      href: "tel:+254726794785",
    },
    {
      local: "0774 794 785",
      international: "+254774794785",
      href: "tel:+254774794785",
    },
  ],
  get whatsappNumber() {
    return import.meta.env.VITE_WHATSAPP_NUMBER?.trim() || defaultWhatsAppNumber;
  },
  whatsappConfirmation: "[EDIT: confirm WhatsApp number]",
  email: "orchidzevent@gmail.com",
  postalAddress: "P.O. Box 1793-00902",
  location: "Dagoretti Corner, off Ngong Road, Nairobi",
  mapListingName: "OrchidzEvents",
  facebook: {
    name: "Orchid Event Planners O.E.P",
    url: "[EDIT]",
  },
  services: [
    "Tents and Decor",
    "Event Management",
    "Floral Decor",
    "End of Year Party Decor and Organization",
    "Wedding Planning and Decor",
    "Graduation Decor",
    "AGM Decor and Planning",
    "Birthday Parties",
    "Office Parties",
    "All Kinds of Decor Lighting",
    "Potted Plants",
  ],
  clients: [
    "Alexander Forbes",
    "China Airlines",
    "Brides",
    "CITAM",
    "Human Capital Synergies (HCS) Africa",
    "Outdoor Occasions",
    "PTA Bank",
    "The Panari Hotel Nairobi",
    "Tetra Pak",
    "Strathmore University",
    "Neptune Hotels",
    "EBARA",
    "Zamara",
    "ECU Worldwide",
  ],
  hours: "[EDIT: confirm business hours]",
};

export function createWhatsAppMessage(message) {
  return `Hi ${business.shortName}, ${message}`;
}
