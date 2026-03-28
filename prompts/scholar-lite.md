---
name: scholar-lite
description: Clean minimal academic-inspired light theme with blue accents, card-based layout
style: light, minimal, clean, academic
industries: ["construction", "real estate", "painting", "plumbing", "electrical", "landscaping", "renovation", "cleaning", "handyman", "roofing", "hvac", "carpentry", "contracting", "interior design", "architecture"]
---

Stack: React 18 + TypeScript + Vite + Tailwind CSS + Framer Motion + lucide-react

Fonts (Google Fonts):
Inter (weights 400, 500, 600, 700, 800) -- body/sans font-sans

Design System (CSS variables in :root):

--background: 0 0% 100% (pure white)
--foreground: 222 47% 11% (slate-900 #0f172a)
--primary: 217 91% 60% (#3b82f6 — blue-500)
--primary-dark: 221 83% 53% (#2563eb — blue-600)
--card: 210 40% 98% (slate-50)
--muted: 215 16% 47% (slate-500)
--muted-foreground: 215 20% 65% (slate-400)
--border: 214 32% 91% (slate-200)
--radius: 0.75rem

LIGHT MODE design. Clean, professional, lots of white space.

Global patterns:
Section labels: text-sm font-semibold text-primary uppercase tracking-wider
Headings: font-bold text-foreground. Hero: text-4xl md:text-5xl lg:text-7xl. Sections: text-3xl md:text-4xl
Body text: text-muted text-base leading-relaxed
Buttons - Primary: bg-primary text-white px-6 py-3 rounded-lg font-medium hover:bg-primary-dark transition-colors
Buttons - Secondary: border border-border text-foreground px-6 py-3 rounded-lg font-medium hover:bg-slate-50 transition-colors
Cards: bg-card rounded-2xl border border-border p-6 hover:shadow-md hover:scale-[1.01] transition-all duration-300
Animations: Framer Motion whileInView with viewport={{ once: true }}, fade-up (y: 20 to 0), ease [0.25, 1, 0.5, 1], staggered delays i * 0.1

SECTION 1 -- Hero (large banner)

Component: HeroSection.tsx
Layout: relative overflow-hidden bg-white
Navigation (sticky top-0 z-50, bg-white/80 backdrop-blur-md border-b border-border):
  Left: Company name -- font-bold text-lg text-foreground
  Center: Nav links (Home, Services, About, Contact) -- text-sm font-medium text-muted hover:text-foreground transition-colors
  Right: "Get a Quote" CTA -- bg-primary text-white px-5 py-2 rounded-lg text-sm font-medium
  Mobile: hamburger menu → full-screen overlay with animated links (Framer Motion slide in from right)

Hero content: max-w-7xl mx-auto px-6 py-20 md:py-32
Grid: grid grid-cols-1 lg:grid-cols-2 gap-12 items-center

Left side (text):
  - Badge/pill: inline-flex items-center gap-2 bg-primary/10 text-primary px-4 py-1.5 rounded-full text-sm font-medium (e.g., industry label or "Trusted Since XXXX")
  - H1: text-4xl md:text-5xl lg:text-7xl font-extrabold text-foreground leading-[1.05] tracking-tight
  - Description: text-lg text-muted mt-6 max-w-lg leading-relaxed (from data.description, first 2 sentences)
  - Two CTA buttons (flex gap-4 mt-8): "Our Services" (primary) + "Contact Us" (secondary)

Right side (image):
  - rounded-2xl overflow-hidden shadow-2xl
  - data.hero_image as <img> with object-cover, aspect-[4/3]
  - If no hero image: bg-gradient-to-br from-primary/10 to-blue-50 with centered lucide icon
  - Framer Motion: scale 0.95 to 1, opacity 0 to 1, duration 0.8

SECTION 2 -- Services (card grid)

Component: ServicesSection.tsx
Layout: py-20 md:py-28 px-6 bg-slate-50/50
Inner: max-w-7xl mx-auto

Header (text-center):
  - Label: "Our Services" -- text-sm font-semibold text-primary uppercase tracking-wider
  - H2: "What We Offer" -- text-3xl md:text-4xl font-bold text-foreground mt-3
  - Subtitle: text-muted text-lg mt-4 max-w-2xl mx-auto

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-14
Each card: bg-white rounded-2xl border border-border p-8 hover:shadow-lg hover:border-primary/20 transition-all duration-300
  - Icon: w-12 h-12 rounded-xl bg-primary/10 flex items-center justify-center mb-5 (lucide icon in text-primary)
  - Title: text-lg font-semibold text-foreground
  - Description: text-sm text-muted mt-3 leading-relaxed
  - "Learn more →" link: text-primary text-sm font-medium mt-4 inline-flex items-center gap-1, arrow translates right on hover

Populate from data.services. Show up to 6. Pick appropriate lucide icons per service (Wrench, Paintbrush, Home, Hammer, Zap, Droplets, etc. based on name keywords).

SECTION 3 -- About / Company (two-column)

Component: AboutSection.tsx
Layout: py-20 md:py-28 px-6
Inner: max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center

Left -- Image grid (2x2 mosaic):
  - grid grid-cols-2 gap-4
  - Use up to 4 images from data.gallery or data.projects[].image
  - Each: rounded-xl overflow-hidden aspect-square object-cover
  - If fewer images: use 1 large image spanning full width, rounded-2xl
  - Framer Motion: staggered fade-in, delay i * 0.15

Right -- Content:
  - Label: "About Us" -- text-sm font-semibold text-primary uppercase tracking-wider
  - H2: Company name or "Why Choose Us" -- text-3xl md:text-4xl font-bold text-foreground mt-3
  - Description: text-muted leading-relaxed mt-6 (data.description)
  - Feature list (mt-8, space-y-4): 3-4 bullet points with Check icon (text-primary) + text
    Derive from data.certifications, or generate relevant quality points for the industry
  - Contact info block (mt-8, p-4 bg-slate-50 rounded-xl border border-border):
    Phone + email + address in compact layout with lucide icons

SECTION 4 -- Stats bar

Component: StatsSection.tsx
Layout: py-16 md:py-20 bg-primary text-white
Inner: max-w-7xl mx-auto px-6 grid grid-cols-2 md:grid-cols-4 gap-8 text-center

Each stat:
  - Value: text-4xl md:text-5xl font-extrabold (animated count-up on scroll, Framer Motion + useInView)
  - Label: text-sm text-white/70 mt-2 font-medium

Generate relevant stats from company data. Fallbacks: "10+" years, "500+" projects, "100%" satisfaction, "24/7" availability.

SECTION 5 -- Projects / Portfolio (if data available)

Component: ProjectsSection.tsx (only render if data.projects.length > 0)
Layout: py-20 md:py-28 px-6
Inner: max-w-7xl mx-auto

Header (flex justify-between items-end):
  Left: Label "Recent Work" + H2 "Our Projects"
  Right: "View All →" link

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 mt-12
Each card: group rounded-2xl overflow-hidden border border-border bg-white
  - Image: aspect-[4/3] overflow-hidden. <img> with group-hover:scale-105 transition-transform duration-700
  - Content (p-6):
    - Title: text-lg font-semibold text-foreground
    - Description: text-sm text-muted mt-2 line-clamp-2
    - Meta row: year + location in text-xs text-muted/60 mt-3

SECTION 6 -- Testimonials

Component: TestimonialsSection.tsx
Layout: py-20 md:py-28 px-6 bg-slate-50/50
Inner: max-w-7xl mx-auto

Header (text-center):
  - Label: "Testimonials"
  - H2: "What Our Clients Say"

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-14
Each card: bg-white rounded-2xl border border-border p-8
  - Stars row: flex gap-1, 5 Star icons (w-4 h-4 text-amber-400 fill-amber-400)
  - Quote: text-foreground/80 text-[15px] leading-relaxed mt-4 italic
  - Author (mt-6 flex items-center gap-3):
    - Avatar: w-10 h-10 rounded-full bg-primary/10 text-primary font-semibold text-sm flex items-center justify-center (first initial)
    - Name: text-sm font-semibold text-foreground
    - Context: text-xs text-muted

SECTION 7 -- FAQ (if data.faqs available)

Component: FAQSection.tsx (only render if data.faqs.length > 0)
Layout: py-20 md:py-28 px-6
Inner: max-w-3xl mx-auto

Header (text-center): Label "FAQ" + H2 "Common Questions"

Accordion items (mt-12 space-y-3):
Each: border border-border rounded-xl overflow-hidden
  - Button (w-full px-6 py-5 flex justify-between items-center text-left):
    - Question text: font-medium text-foreground
    - ChevronDown icon: w-5 h-5 text-muted, rotates 180deg when open
  - Answer panel (AnimatePresence, Framer Motion height animation):
    - px-6 pb-5 text-muted text-sm leading-relaxed

SECTION 8 -- CTA + Footer

CTA: py-20 md:py-28 px-6 bg-primary rounded-3xl mx-6 my-12 text-white text-center
  - H2: "Ready to Get Started?" -- text-3xl md:text-4xl font-bold
  - Description: text-white/80 text-lg mt-4 max-w-xl mx-auto
  - Two buttons (flex gap-4 justify-center mt-8):
    - "Contact Us" -- bg-white text-primary px-8 py-3.5 rounded-lg font-medium
    - "Call Now" -- border border-white/30 text-white px-8 py-3.5 rounded-lg font-medium
  - Phone number: text-white/60 text-sm mt-6

Footer: border-t border-border py-12 px-6
Inner: max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8
  - Col 1: Company name (font-bold text-lg) + tagline (text-sm text-muted mt-2)
  - Col 2: "Quick Links" -- nav links (text-sm text-muted hover:text-foreground)
  - Col 3: "Contact" -- phone, email, address (text-sm text-muted, with lucide icons)
  - Col 4: "Follow Us" -- social icons (text-muted hover:text-primary)
Bottom bar: mt-8 pt-6 border-t border-border flex justify-between text-xs text-muted

Key Dependencies: framer-motion, lucide-react, tailwindcss-animate
Tailwind Config: fontFamily: { sans: ["'Inter'", "sans-serif"] }, colors: { primary: "#3b82f6" }
