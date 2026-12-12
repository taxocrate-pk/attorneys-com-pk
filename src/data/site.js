// Single source for site facts. Number/address per RULES (Number Map, 12 Dec 2026).
export const site = {
  name: 'Attorneys of Pakistan',
  url: 'https://attorneys.com.pk',
  waNumber: '923166644789',
  waDisplay: '0316 6644789',
  waText: 'Assalam o Alaikum, I found Attorneys of Pakistan and need advice on a commercial or litigation matter.',
  office: { name: 'Munir Mobile Mall, Block 17, Gulistan-e-Jauhar, Karachi', street: 'Munir Mobile Mall, Block 17, Gulistan-e-Jauhar', city: 'Karachi' },
  branches: ['Islamabad', 'Lahore', 'Rawalpindi', 'Hyderabad', 'Faisalabad'],
  // copied exactly from the previous one-page site (city cards)
  cityCards: [
    { city: 'Lahore', addr: 'Al-Mairaj Arcade, Near Surayya Azeem Trust Hospital, Bahawalpur Road, Chauburji Chowk, Lahore', wa: '923331127835', show: '0333 1127835' },
    { city: 'Islamabad', addr: 'Laraib Plaza, Karachi Company, G-9 Markaz, Islamabad', wa: '923331127836', show: '0333 1127836' },
  ],
  copyrightYear: 2024,
  updated: '2026-12-12',
  updatedText: '12 December 2026',
};
export const wa = (extra = '') => `https://wa.me/${site.waNumber}?text=${encodeURIComponent(extra || site.waText)}`;

export const people = {
  fiaz: { name: 'Fiaz Ahmed Khakh', role: 'Advocate Supreme Court', photo: 'fiaz-ahmed-khakh' },
  mohsin: { name: 'Mohsin Ali Shah', role: 'Senior Taxation and Corporate Consulting Lawyer', photo: 'mohsin-ali-shah' },
  kashif: { name: 'Kashif Mumtaz', role: 'Advocate High Court', photo: 'kashif-mumtaz' },
  usman: { name: 'Muhammad Usman Bhatti', role: 'Advocate High Court', photo: 'muhammad-usman-bhatti' },
  kahloon: { name: 'Muhammad Junaid Kahloon', role: 'Advocate High Court', photo: 'muhammad-junaid-kahloon' },
  rana: { name: 'Rana Shafqat Rasool', role: 'Advocate High Court', photo: 'rana-shafqat-rasool' },
  khalid: { name: 'Khalid Mumtaz', role: 'Advocate High Court', photo: 'khalid-mumtaz' },
  shahnawaz: { name: 'Shah Nawaz', role: 'Advocate Sindh High Court', photo: 'shah-nawaz' },
  shankar: { name: 'Shankar Lal Kataria', role: 'Advocate High Court', photo: 'shankar-lal-kataria-2' },
};
