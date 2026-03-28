---
name: service-clean
description: Clean minimal light/dark service business design inspired by 3dinterior architecture theme
style: minimal, clean, professional, light-with-dark-mode
industries: ["construction", "real estate", "painting", "plumbing", "electrical", "landscaping", "renovation", "cleaning", "handyman", "roofing", "hvac", "carpentry", "contracting", "interior design", "architecture"]
---

Stack: React 18 + TypeScript + Vite + Tailwind CSS + Framer Motion + lucide-react

Fonts (self-hosted or Google Fonts):
Inter (weights 400, 500, 600, 700, 900) -- body/sans font-sans

Design System (CSS variables in :root, all HSL):

--background: 220 14% 96% (light gray #f6f6f8)
--background-dark: 222 25% 10% (#111621)
--foreground: 222 47% 11% (slate-900 #0f172a)
--foreground-dark: 210 40% 96% (slate-100 #f1f5f9)
--primary: 221 84% 44% (#1754cf) -- accent blue
--card: 0 0% 100% (white)
--card-dark: 222 25% 14%
--muted: 215 16% 47% (slate-500)
--muted-foreground: 215 25% 27% (slate-700)
--border: 210 40% 96% (slate-100)
--border-dark: 217 33% 17% (slate-800)
--radius: 0.75rem

The site should work in LIGHT MODE by default. Clean, minimal, professional.

Global patterns:
Section labels: uppercase text-xs font-semibold tracking-widest text-primary
Headings: font-bold text-foreground. Size: text-4xl md:text-5xl lg:text-6xl for hero, text-3xl md:text-4xl for sections
Body text: text-muted leading-relaxed text-base md:text-lg
Buttons - Primary: bg-primary text-white px-6 py-3 rounded-lg font-medium hover:opacity-90 transition
Buttons - Secondary: border border-border text-foreground px-6 py-3 rounded-lg font-medium hover:bg-foreground/5 transition
Cards: bg-card rounded-2xl border border-border overflow-hidden hover:shadow-lg transition-shadow duration-300
Images: rounded-2xl overflow-hidden, grayscale-0 hover:grayscale-0 transition (or subtle scale on hover)
Animations: Framer Motion whileInView with viewport={{ once: true }}, ease [0.25, 1, 0.5, 1], staggered delays i * 0.1

SECTION 1 -- Hero (full viewport)

Component: HeroSection.tsx
Layout: relative min-h-screen flex items-center justify-center text-center
Background: Full-bleed image (data.hero_image) with dark overlay (bg-black/40) on top. Use <img> with object-cover.
If no hero image: use a gradient background bg-gradient-to-br from-slate-100 to-slate-200.

Navigation bar (absolute top-0, z-20, full width):
Left: Company name/logo -- text-white font-bold text-lg tracking-wider uppercase
Center: Nav links -- Home, Services, Projects, Contact -- text-white/80 text-sm font-medium tracking-wide, hover:text-white
Right: "Inquire" or "Contact" CTA button -- bg-white/10 backdrop-blur border border-white/20 text-white px-5 py-2 rounded-full text-sm font-medium hover:bg-white/20

On mobile: hamburger menu with slide-in overlay (bg-background, full screen, animated with Framer Motion)

Hero content (centered, z-10, text-white):
Small label above heading: uppercase tracking-[0.25em] text-xs font-medium text-white/70 (e.g., company industry)
H1: text-5xl md:text-7xl lg:text-9xl font-bold leading-[0.9] tracking-tight
Subtitle: text-lg md:text-xl text-white/70 max-w-2xl mx-auto mt-6
Two CTA buttons side by side (mt-8, flex gap-4, centered):
  - "View Services" -- bg-white text-foreground px-8 py-3.5 rounded-lg font-medium
  - "About Us" -- border border-white/30 text-white px-8 py-3.5 rounded-lg font-medium

Scroll indicator at bottom: animated bounce chevron-down icon, text-white/50

SECTION 2 -- Services Grid (Selected Works style)

Component: ServicesSection.tsx
Layout: py-24 md:py-32 px-6, max-w-7xl mx-auto
Header row (flex justify-between items-end):
Left side:
  - Label: "Services" -- uppercase text-xs font-semibold tracking-widest text-primary
  - H2: "What We Do" -- text-3xl md:text-4xl font-bold text-foreground mt-2
Right side:
  - "All Services" link with arrow icon, text-muted hover:text-foreground, arrow translates right on hover (group-hover:translate-x-1)

Cards grid: grid grid-cols-1 md:grid-cols-2 gap-8 md:gap-12 mt-12
Each service card:
  - Image area: aspect-[4/3] overflow-hidden rounded-2xl. Image with object-cover, subtle scale on hover (group-hover:scale-105 transition-transform duration-700)
  - Below image: mt-4
  - Service name: text-xl font-semibold text-foreground
  - Category pill: text-sm text-muted (e.g., the service type)
  - Brief description: text-sm text-muted mt-2

Populate from data.services (show first 4). Use data.gallery or data.projects images if available, otherwise use gradient placeholder cards.

SECTION 3 -- Approach / About (two-column layout)

Component: ApproachSection.tsx
Layout: py-24 md:py-32 px-6, max-w-7xl mx-auto
Grid: grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-20 items-center

Left -- Image:
  - rounded-2xl overflow-hidden aspect-[3/4] relative
  - Use a company image (gallery, project image, or hero as fallback)
  - Subtle border overlay: absolute inset-0 border border-foreground/5 rounded-2xl
  - Framer Motion: fade in + slight scale (0.95 to 1), duration 0.8

Right -- Content:
  - Label: "Our Approach" or "About Us" -- uppercase text-xs font-semibold tracking-widest text-primary
  - H2: Bold heading from company description context -- text-3xl md:text-4xl font-bold text-foreground mt-2
  - Description: text-muted text-base md:text-lg leading-relaxed mt-6 (use data.description)

  Two feature cards (grid grid-cols-1 sm:grid-cols-2 gap-6 mt-10):
  Each card: p-6 bg-foreground/[0.02] border border-border rounded-xl
    - Icon: lucide-react icon (e.g., Target for precision, Heart for quality), w-8 h-8 text-primary mb-3
    - Title: text-base font-semibold text-foreground
    - Description: text-sm text-muted mt-1

  Derive the two features from company services or certifications. Fallback: "Quality" + "Reliability"

  CTA button: mt-8, "Learn More" or "Contact Us" -- primary button style

SECTION 4 -- Stats / Numbers bar

Component: StatsSection.tsx
Layout: py-16 md:py-24 bg-foreground text-white (dark strip across full width)
Inner: max-w-7xl mx-auto px-6, grid grid-cols-2 md:grid-cols-4 gap-8 text-center

Each stat:
  - Value: text-4xl md:text-5xl font-bold (animated count-up on scroll with Framer Motion)
  - Label: text-sm text-white/60 uppercase tracking-wider mt-2

Generate relevant stats from company data (years in business, projects completed, team size, etc.). If not available, use sensible defaults for the industry.

SECTION 5 -- Testimonials

Component: TestimonialsSection.tsx
Layout: py-24 md:py-32 px-6, max-w-7xl mx-auto

Header:
  - Label: "Testimonials" -- uppercase text-xs font-semibold tracking-widest text-primary
  - H2: "What Our Clients Say" -- text-3xl md:text-4xl font-bold text-foreground mt-2

Cards: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 mt-12
Each card: bg-card border border-border rounded-2xl p-8 flex flex-col justify-between
  - Quote icon: lucide-react Quote icon, w-8 h-8 text-primary/20 mb-4
  - Quote text: text-foreground/80 text-[15px] leading-relaxed italic
  - Author row (mt-6, flex items-center gap-3):
    - Avatar circle: w-10 h-10 rounded-full bg-primary text-white flex items-center justify-center font-semibold text-sm (first initial)
    - Name: text-sm font-semibold text-foreground
    - Role: text-xs text-muted

Populate from data.testimonials. Show up to 3.

SECTION 6 -- CTA + Footer

Component: CTAFooterSection.tsx

CTA area: py-24 md:py-32 bg-foreground/[0.02]
Inner: max-w-3xl mx-auto text-center px-6
  - Label: "Get in Touch" pill -- uppercase text-xs font-semibold tracking-widest text-primary
  - H2: "Ready to Start Your Project?" -- text-3xl md:text-4xl font-bold text-foreground mt-4
  - Description: text-muted text-lg mt-4
  - Two buttons (flex gap-4 justify-center mt-8):
    - "Contact Us" -- primary button
    - "View Our Work" -- secondary button
  - Contact info below buttons (mt-8): phone + email in text-muted text-sm

Footer: border-t border-border mt-0 pt-8 pb-8 px-6
Inner: max-w-7xl mx-auto
Top row (flex justify-between items-start, responsive grid on mobile):
  - Company branding: name (font-bold text-lg) + brief tagline (text-sm text-muted mt-2, max-w-xs)
  - Links column: "Connect" heading + social links (Instagram, LinkedIn, etc.) -- text-muted text-sm hover:text-foreground
  - Contact column: "Inquiries" heading + email + phone -- text-muted text-sm

Bottom row (mt-8 pt-6 border-t border-border flex justify-between):
  - Copyright: text-muted text-xs
  - Privacy + Terms links: text-muted text-xs hover:text-foreground

Key Dependencies: framer-motion, lucide-react, tailwindcss-animate

Tailwind Config Extras:
fontFamily: { sans: ["'Inter'", "sans-serif"] }
colors: { primary: "#1754cf" }
