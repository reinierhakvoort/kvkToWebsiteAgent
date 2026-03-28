---
name: astroflow
description: Dark gradient corporate design with cyan-blue and gold-orange accents, logistics/manufacturing inspired
style: dark, gradient, corporate, bold
industries: ["construction", "real estate", "painting", "plumbing", "electrical", "landscaping", "renovation", "cleaning", "handyman", "roofing", "hvac", "carpentry", "contracting", "interior design", "architecture"]
---

Stack: React 18 + TypeScript + Vite + Tailwind CSS + Framer Motion + lucide-react

Fonts (Google Fonts):
Inter (weights 400, 500, 600, 700, 800) -- body/sans font-sans

Design System (CSS variables in :root):

--background: 225 10% 15% (#23262d — dark charcoal)
--foreground: 0 0% 100% (white)
--card: 225 12% 18% (slightly lighter dark)
--card-hover: 225 12% 22%
--muted: 220 10% 55% (#858b98)
--muted-foreground: 220 10% 70%
--border: 225 10% 25%
--radius: 0.75rem

Signature gradients:
  - Primary gradient: bg-gradient-to-r from-[#4af2c8] to-[#2f4cb3] (cyan → deep blue) -- used on CTA buttons, accent borders, highlights
  - Secondary gradient: bg-gradient-to-r from-[#f8e42e] to-[#ff7d54] (gold → orange) -- used for secondary accents, badges, hover states
  - Gradient text: bg-clip-text text-transparent bg-gradient-to-r from-[#4af2c8] to-[#2f4cb3]

DARK MODE design. Bold, professional, corporate feel with glowing gradient accents.

Global patterns:
Section labels: uppercase text-xs font-semibold tracking-[0.2em] with gradient text (bg-clip-text text-transparent)
Headings: font-bold text-white. Hero: text-4xl md:text-5xl lg:text-6xl. Sections: text-3xl md:text-4xl
Body text: text-muted text-base leading-relaxed
Buttons - Primary: gradient background (from-[#4af2c8] to-[#2f4cb3]) text-background font-semibold px-7 py-3.5 rounded-lg hover:opacity-90 transition
Buttons - Secondary: border border-border text-foreground px-7 py-3.5 rounded-lg font-medium hover:bg-card transition
Cards: bg-card rounded-2xl border border-border p-8 hover:border-[#4af2c8]/30 transition-all duration-500
  - Optional gradient border effect: pseudo-element with gradient border on hover
Animations: Framer Motion whileInView with viewport={{ once: true }}, ease [0.25, 1, 0.5, 1], staggered delays i * 0.12

SECTION 1 -- Hero

Component: HeroSection.tsx
Layout: relative min-h-screen flex items-center bg-background overflow-hidden

Background effects:
  - Gradient orb top-right: absolute -top-40 -right-40 w-[600px] h-[600px] bg-gradient-to-br from-[#4af2c8]/10 to-[#2f4cb3]/10 rounded-full blur-3xl
  - Gradient orb bottom-left: absolute -bottom-40 -left-40 w-[500px] h-[500px] bg-gradient-to-br from-[#f8e42e]/5 to-[#ff7d54]/5 rounded-full blur-3xl
  - Subtle grid pattern overlay (optional): bg-[url] or CSS grid lines at very low opacity

Navigation (fixed top-0 z-50, bg-background/80 backdrop-blur-lg border-b border-border):
  Left: Company name -- font-bold text-xl text-white tracking-wider
  Center: Nav links -- text-sm font-medium text-muted hover:text-white transition-colors
  Right: "Get Started" gradient CTA button
  Mobile: hamburger → full overlay (bg-background) with stacked links, gradient accents

Hero content: max-w-7xl mx-auto px-6 py-24 md:py-32
Grid: grid grid-cols-1 lg:grid-cols-2 gap-16 items-center

Left (text):
  - Gradient badge: inline-flex items-center gap-2, border border-[#4af2c8]/30 rounded-full px-4 py-1.5 text-xs font-semibold tracking-wider (gradient text, e.g. industry name)
  - H1: text-4xl md:text-5xl lg:text-6xl font-bold text-white leading-[1.1] tracking-tight
    One key word or line in gradient text for emphasis
  - Description: text-lg text-muted mt-6 max-w-lg
  - Two buttons (flex gap-4 mt-8): primary gradient + secondary outline
  - Stats row below buttons (flex gap-8 mt-10):
    Two mini stats: value in text-2xl font-bold text-white, label in text-xs text-muted uppercase tracking-wider

Right (image/visual):
  - rounded-2xl overflow-hidden border border-border
  - data.hero_image as image, or gradient placeholder with company icon
  - Gradient border glow effect: ring-1 ring-[#4af2c8]/20
  - Framer Motion: slide in from right (x: 40 to 0), fade in, duration 0.8

SECTION 2 -- Features / Services

Component: FeaturesSection.tsx
Layout: py-24 md:py-32 px-6 bg-background
Inner: max-w-7xl mx-auto

Header (text-center):
  - Gradient label: "Our Services"
  - H2: "What We Deliver" -- text-white text-3xl md:text-4xl font-bold mt-3
  - Subtitle: text-muted max-w-2xl mx-auto mt-4

Scrolling horizontal strip (optional): border-y border-border py-4 mt-10 mb-14. Service names scrolling marquee style, text-muted/30 text-sm uppercase tracking-widest.

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-14
Each card: bg-card rounded-2xl border border-border p-8 group hover:border-[#4af2c8]/30 transition-all duration-500
  - Icon area: w-14 h-14 rounded-xl bg-gradient-to-br from-[#4af2c8]/10 to-[#2f4cb3]/10 flex items-center justify-center mb-6
    Lucide icon: w-7 h-7 text-[#4af2c8]
  - Title: text-xl font-semibold text-white
  - Description: text-muted text-sm mt-3 leading-relaxed
  - Bottom link: "Learn more →" text-[#4af2c8]/60 group-hover:text-[#4af2c8] text-sm mt-5, arrow translates right

Populate from data.services (up to 6).

SECTION 3 -- About (image + text split)

Component: AboutSection.tsx
Layout: py-24 md:py-32 px-6
Inner: max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center

Left -- Image:
  - rounded-2xl overflow-hidden border border-border relative
  - Image with aspect-[4/3] object-cover
  - Gradient overlay at bottom: absolute bottom-0 inset-x-0 h-1/3 bg-gradient-to-t from-background to-transparent
  - Framer Motion: fade + scale

Right -- Content:
  - Gradient label: "About Us"
  - H2: text-3xl md:text-4xl font-bold text-white mt-3
  - Description: text-muted leading-relaxed mt-6
  - Two feature cards (grid grid-cols-2 gap-4 mt-8):
    Each: p-5 bg-card border border-border rounded-xl
    - Gradient icon (w-10 h-10 rounded-lg bg-gradient-to-br from-[#4af2c8]/10 to-[#2f4cb3]/10 flex items-center justify-center mb-3)
    - Title: text-sm font-semibold text-white
    - Desc: text-xs text-muted mt-1
  - CTA: gradient button mt-8

SECTION 4 -- Numbers / Stats

Component: NumbersSection.tsx
Layout: py-20 md:py-28 relative overflow-hidden
Background: subtle gradient — bg-gradient-to-b from-background via-card to-background

Inner: max-w-7xl mx-auto px-6
Header (text-center): Gradient label + H2 "By the Numbers"

Metrics: grid grid-cols-2 md:grid-cols-4 gap-px bg-border rounded-2xl overflow-hidden border border-border mt-14
Each cell: bg-background p-8 md:p-12 text-center
  - Value: text-4xl md:text-5xl font-bold text-white (animated count-up on scroll)
    Key number or suffix in gradient text
  - Label: text-sm text-muted mt-2 font-medium
  - Sublabel: text-xs text-muted/50 mt-1

Generate relevant metrics from company data.

SECTION 5 -- Testimonials

Component: TestimonialsSection.tsx
Layout: py-24 md:py-32 px-6
Inner: max-w-7xl mx-auto

Header: Gradient label + H2

Cards: grid grid-cols-1 md:grid-cols-3 gap-6 mt-14
Each card: bg-card rounded-2xl border border-border p-8 relative
  - Decorative quote: absolute top-4 right-6 text-6xl text-[#4af2c8]/10 font-serif
  - Quote text: text-muted-foreground text-[15px] leading-relaxed
  - Author (mt-6 flex items-center gap-3):
    - Avatar: w-10 h-10 rounded-full bg-gradient-to-r from-[#4af2c8] to-[#2f4cb3] flex items-center justify-center text-background font-semibold text-sm (initial)
    - Name: text-sm font-medium text-white
    - Role: text-xs text-muted

SECTION 6 -- CTA + Footer

CTA section: py-24 md:py-32 px-6 relative
Background: gradient orbs (same as hero but centered)
Inner: max-w-3xl mx-auto text-center
  - Gradient label badge
  - H2: text-3xl md:text-4xl font-bold text-white
  - Description: text-muted text-lg mt-4
  - Two buttons (flex gap-4 justify-center mt-8): gradient primary + outline secondary

Footer: border-t border-border mt-12 pt-10 pb-8 px-6
Inner: max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8
  - Col 1: Company name (font-bold text-xl text-white) + tagline (text-sm text-muted mt-2)
  - Col 2: Quick links -- text-sm text-muted hover:text-white
  - Col 3: Contact info -- text-sm text-muted with icons
  - Col 4: Social links with gradient hover effects
Bottom: mt-8 pt-6 border-t border-border flex justify-between text-xs text-muted

Key Dependencies: framer-motion, lucide-react, tailwindcss-animate
Tailwind Config: fontFamily: { sans: ["'Inter'", "sans-serif"] }
