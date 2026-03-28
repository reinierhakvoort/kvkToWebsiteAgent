---
name: fitzone
description: Energetic modern light theme with bold typography, vibrant accents, feature-rich sections
style: light, energetic, bold, modern
industries: ["construction", "real estate", "painting", "plumbing", "electrical", "landscaping", "renovation", "cleaning", "handyman", "roofing", "hvac", "carpentry", "contracting", "interior design", "architecture"]
---

Stack: React 18 + TypeScript + Vite + Tailwind CSS + Framer Motion + lucide-react

Fonts (Google Fonts):
Inter (weights 400, 500, 600, 700, 800, 900) -- body/sans font-sans

Design System (CSS variables in :root):

--background: 0 0% 100% (white)
--foreground: 222 47% 11% (#0f172a slate-900)
--primary: 217 91% 60% (#3b82f6 blue-500)
--primary-dark: 221 83% 53% (#2563eb blue-600)
--secondary: 160 84% 39% (#0d9488 teal-600)
--accent: 25 95% 53% (#f97316 orange-500)
--card: 210 40% 98% (#f8fafc slate-50)
--muted: 215 16% 47% (slate-500)
--border: 214 32% 91% (slate-200)
--success: 142 76% 36% (#16a34a green-600)
--radius: 0.75rem

LIGHT MODE design. Energetic, bold, feature-rich. Generous use of color and visual hierarchy.

Global patterns:
Section labels: inline-flex items-center gap-2 bg-primary/10 text-primary px-4 py-1.5 rounded-full text-sm font-semibold
Headings: font-extrabold text-foreground. Hero: text-4xl md:text-5xl lg:text-6xl. Sections: text-3xl md:text-4xl
Body text: text-muted text-base md:text-lg leading-relaxed
Buttons - Primary: bg-primary text-white px-8 py-4 rounded-xl font-semibold text-base hover:bg-primary-dark transition shadow-lg shadow-primary/25
Buttons - Secondary: bg-foreground text-white px-8 py-4 rounded-xl font-semibold hover:bg-foreground/90 transition
Cards: bg-white rounded-2xl border border-border p-6 md:p-8 shadow-sm hover:shadow-xl transition-shadow duration-300
Animations: Framer Motion whileInView with viewport={{ once: true }}, ease [0.25, 1, 0.5, 1], staggered delays i * 0.08

SECTION 1 -- Hero (split layout)

Component: HeroSection.tsx
Layout: bg-white relative overflow-hidden

Navigation (sticky top-0 z-50 bg-white border-b border-border):
  Left: Company name -- font-bold text-xl text-foreground
  Center: Nav links -- text-sm font-medium text-muted hover:text-foreground
  Right: "Get a Quote" CTA -- bg-primary text-white px-6 py-2.5 rounded-lg font-semibold shadow-md shadow-primary/20
  Mobile: hamburger → slide-down panel with nav links

Hero: max-w-7xl mx-auto px-6 py-16 md:py-24
Grid: grid grid-cols-1 lg:grid-cols-2 gap-12 items-center

Left (text):
  - Badge: bg-success/10 text-success px-4 py-1.5 rounded-full text-sm font-semibold inline-flex items-center gap-2 (e.g. "Award Winning" or "Trusted Since XXXX" with Star icon)
  - H1: text-4xl md:text-5xl lg:text-6xl font-extrabold text-foreground leading-[1.05]
  - Description: text-lg text-muted mt-6 max-w-lg
  - Two buttons (flex gap-4 mt-8): "Our Services" (primary with shadow) + "Learn More" (secondary)
  - Trust indicators (flex gap-6 mt-10): 3 mini stats in a row
    Each: flex items-center gap-2
    - Icon circle: w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center (lucide icon w-4 h-4 text-primary)
    - Value: text-sm font-bold text-foreground
    - Label: text-xs text-muted

Right (image):
  - relative rounded-2xl overflow-hidden shadow-2xl
  - data.hero_image with object-cover, aspect-[4/3] lg:aspect-[3/4]
  - Floating badge (absolute bottom-4 left-4): bg-white rounded-xl shadow-lg p-3 flex items-center gap-3
    - Icon circle with primary bg
    - "XX+ Years Experience" or similar stat
  - Framer Motion: y: 40 to 0, opacity, duration 0.8

SECTION 2 -- Stats ribbon

Component: StatsSection.tsx
Layout: py-8 bg-foreground text-white -mt-1
Inner: max-w-7xl mx-auto px-6 flex flex-wrap justify-between items-center gap-8

5-6 stat items in a horizontal row:
Each: text-center flex-1 min-w-[120px]
  - Value: text-2xl md:text-3xl font-extrabold (animated count-up)
  - Label: text-xs text-white/60 uppercase tracking-wider mt-1

Stats from company data or industry defaults. Include a badge item: "⭐ Best of 2024" or similar.

SECTION 3 -- Why Choose Us (feature grid)

Component: WhyChooseSection.tsx
Layout: py-20 md:py-28 px-6
Inner: max-w-7xl mx-auto

Header (text-center):
  - Pill badge: "Why Choose Us"
  - H2: "What Sets Us Apart" -- text-3xl md:text-4xl font-extrabold mt-4
  - Subtitle: text-muted text-lg mt-4 max-w-2xl mx-auto

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-14
Each card: bg-white rounded-2xl border border-border p-8 text-center hover:shadow-xl hover:-translate-y-1 transition-all duration-300
  - Icon: w-14 h-14 mx-auto rounded-2xl bg-primary/10 flex items-center justify-center mb-5
    Lucide icon w-7 h-7 text-primary
  - Title: text-lg font-bold text-foreground
  - Description: text-sm text-muted mt-3

6 cards. Derive from services/certifications. Fallbacks: "Quality Work", "Licensed & Insured", "On-Time Delivery", "Free Estimates", "Customer Support", "Experienced Team"

SECTION 4 -- Services detail

Component: ServicesSection.tsx
Layout: py-20 md:py-28 px-6 bg-slate-50
Inner: max-w-7xl mx-auto

Header: Pill badge "Our Services" + H2 "What We Offer"

Cards: grid grid-cols-1 md:grid-cols-2 gap-8 mt-14
Each card: bg-white rounded-2xl border border-border overflow-hidden group hover:shadow-xl transition-shadow duration-300
  - Image area: aspect-[16/9] overflow-hidden
    Use gallery/project images, or gradient placeholder
    <img> group-hover:scale-105 transition-transform duration-700
  - Content (p-6):
    - Category pill: inline text-xs font-semibold text-primary bg-primary/10 px-3 py-1 rounded-full
    - Title: text-xl font-bold text-foreground mt-3
    - Description: text-sm text-muted mt-2 leading-relaxed
    - "Book Now →" link: text-primary font-semibold text-sm mt-4 inline-flex items-center gap-1

Populate from data.services (first 4-6).

SECTION 5 -- Testimonials / Success Stories

Component: TestimonialsSection.tsx
Layout: py-20 md:py-28 px-6
Inner: max-w-7xl mx-auto

Header: Pill badge "Testimonials" + H2 "What Our Clients Say"

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-14
Each card: bg-white rounded-2xl border border-border p-8 flex flex-col justify-between shadow-sm
  - Stars: flex gap-0.5 mb-4 — 5 Star icons (w-5 h-5 fill-amber-400 text-amber-400)
  - Quote: text-foreground/80 text-[15px] leading-relaxed italic
  - Author (mt-6 pt-4 border-t border-border flex items-center gap-3):
    - Avatar: w-12 h-12 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center text-white font-bold text-sm (initial)
    - Name: text-sm font-bold text-foreground, line below: text-xs text-muted (role/duration)

SECTION 6 -- FAQ

Component: FAQSection.tsx (only render if data.faqs.length > 0)
Layout: py-20 md:py-28 px-6 bg-slate-50
Inner: max-w-3xl mx-auto

Header (text-center): Pill badge "FAQ" + H2 "Common Questions"

Accordion (mt-12 space-y-3):
Each item: bg-white border border-border rounded-2xl overflow-hidden
  - Toggle button: w-full px-6 py-5 flex justify-between items-center text-left
    - Question: font-semibold text-foreground text-base
    - Plus/Minus icon: w-6 h-6 text-primary, rotates/morphs on toggle
  - Answer (AnimatePresence, height animation):
    - px-6 pb-5 text-muted leading-relaxed

SECTION 7 -- CTA + Footer

CTA: py-20 md:py-28 px-6
Inner: max-w-4xl mx-auto text-center
  - bg-gradient-to-br from-primary to-primary-dark rounded-3xl p-12 md:p-16 text-white shadow-2xl shadow-primary/20
  - H2: text-3xl md:text-4xl font-extrabold
  - Description: text-white/80 text-lg mt-4
  - Two buttons (flex gap-4 justify-center mt-8):
    - "Contact Us" -- bg-white text-primary font-semibold px-8 py-4 rounded-xl shadow-lg
    - "Call Now" -- border-2 border-white/30 text-white px-8 py-4 rounded-xl font-semibold
  - Phone + email (text-white/60 text-sm mt-6 flex justify-center gap-6)

Footer: bg-foreground text-white py-16 px-6
Inner: max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-10
  - Col 1: Company name (font-bold text-2xl) + tagline (text-sm text-white/50 mt-3 max-w-xs)
  - Col 2: "Quick Links" heading (font-semibold text-sm uppercase tracking-wider text-white/40 mb-4) + links (text-sm text-white/60 hover:text-white)
  - Col 3: "Contact" heading + phone, email, address (text-sm text-white/60 with icons)
  - Col 4: "Follow Us" heading + social icon row (text-white/40 hover:text-white)

Newsletter bar (mt-10 pt-8 border-t border-white/10 flex justify-between items-center):
  - "Subscribe to updates" text
  - Input + button combo: bg-white/10 border border-white/20 rounded-xl overflow-hidden flex

Bottom: mt-8 text-center text-xs text-white/30

Key Dependencies: framer-motion, lucide-react, tailwindcss-animate
Tailwind Config: fontFamily: { sans: ["'Inter'", "sans-serif"] }, colors: { primary: "#3b82f6", secondary: "#0d9488", accent: "#f97316" }
