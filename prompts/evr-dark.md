---
name: evr-dark
description: Dark premium consultancy design with steel blue to warm gold gradient accent
style: dark, premium, corporate
industries: ["consulting", "sustainability", "professional services", "manufacturing", "engineering"]
---

Stack: React 18 + TypeScript + Vite + Tailwind CSS + Framer Motion + hls.js (for Mux HLS streams)

Fonts (Google Fonts):

Geist (weights 300-700) -- body/sans font-sans
Gilda Display -- display/serif font-display (used for italic accent headings)
Design System (CSS variables in :root, all HSL):

--background: 0 0% 0% (pure black)
--foreground: 0 0% 100% (pure white)
--card: 0 0% 6%
--muted: 0 0% 15%
--muted-foreground: 0 0% 65%
--border: 0 0% 20%
--radius: 0.5rem
Signature gradient accent: bg-gradient-to-r from-[hsl(220,70%,78%)] to-[hsl(40,80%,82%)] (steel blue to warm gold). Used on all CTA buttons and avatar circles.
Global patterns:
Section tags: Arrow icon + uppercase text, tracking-[0.25em], text-xs font-medium
Pill badges: border border-foreground/20 rounded-full px-5 py-1.5 text-[10px] tracking-[0.25em] uppercase text-foreground/60
Headings: font-light for main text, font-display italic for the accent line. Tight tracking: -tracking-[0.04em]. Size: clamp(2rem,4vw,3.5rem)
Cards: rounded-2xl border border-foreground/[0.08] bg-foreground/[0.03]
Animations: Framer Motion whileInView with viewport={{ once: true }}, ease [0.25, 1, 0.5, 1], staggered delays i * 0.12

SECTION 1 -- Hero (full viewport height)

Component: HeroSection.tsx
Layout: min-h-screen flex flex-col justify-between. Content pushed to bottom on desktop, top on mobile.
Video background:
<video autoPlay muted loop playsInline
  className="absolute inset-0 w-full h-full object-cover z-0 object-[37%_center]"
/>
Use company hero_image or a gradient fallback if no video is available.
Top gradient overlay: absolute inset-x-0 top-0 h-60 bg-gradient-to-b from-background to-transparent z-[1] -- creates seamless black-to-video fade.
Navigation bar (z-10):

Left: Hamburger "Menu" button -- pill-shaped with border (border-foreground/30 rounded-full), two horizontal lines (w-7 h-[2px]) + "MENU" text

Center: Company name/logo -- text-2xl font-bold tracking-wider, absolutely centered with left-1/2 -translate-x-1/2

Right (desktop only): Nav link pill buttons (same border style) + "Get Started" gradient CTA button

Full-screen menu overlay (AnimatePresence):
Animate with clipPath: circle() -- opens from circle(0% at 80px 40px) to circle(150% at 80px 40px), duration 0.7s, ease [0.76, 0, 0.24, 1]
White background (bg-foreground), dark text (text-background)
Close button top-left (pill with X icon)
Menu links: each is a full-width row with border-b border-background/10 py-6, font size clamp(2rem,5vw,4.5rem) font-light, hover slides text right (group-hover:translate-x-4), arrow icon on right

Staggered entrance: delay: 0.15 + i * 0.08, slide from x: -60

Bottom strip: company name left, copyright right, fades in at delay 0.6
Hero content (bottom-left):
Tag line: Arrow icon + company tagline
H1 headline (3 lines): font-light. Last line: font-display (Gilda Display italic serif). Size: clamp(2rem,6vw,5rem). Leading: 0.9. Tracking: -0.2em.

Right-side widget (bottom-right on desktop):
SVG circular progress ring: radius 54, circumference calculated, animated strokeDashoffset. White stroke on 15% opacity track. w-20 h-20. Rotated -90deg. Animates with CSS transition-all duration-1000 ease-out.
Short description text below the ring.

Client marquee bar (bottom):
Top row: "Our Partners" left, tagline right
Scrolling strip: border-t border-foreground/10 py-5, CSS keyframe marquee: translateX(0) to translateX(-50%) at 20s linear infinite
Client/partner names (duplicated for seamless loop): styled text-foreground/50 text-lg font-medium tracking-wide, gap-16

SECTION 2 -- Features (3-card grid)
Component: FeaturesSection.tsx
Layout: py-24 md:py-36 px-6 md:px-10, max-w-7xl mx-auto
Background detail: Subtle gradient orb -- absolute top-0 left-1/2 -translate-x-1/2 w-[600px] h-[400px] bg-gradient-to-b from-[hsl(220,70%,78%,0.06)] to-transparent rounded-full blur-3xl
Header row (flex, items-end, justify-between):
Left: Arrow + "What We Do" tag. H2: main heading with italic serif second line

Right: subtitle paragraph text-foreground/50 text-sm max-w-sm
3 cards (grid grid-cols-1 md:grid-cols-3 gap-6):
Each card: rounded-2xl border border-foreground/[0.08] bg-foreground/[0.03] backdrop-blur-sm p-8 md:p-10. Hover: border-foreground/[0.15] bg-foreground/[0.05]. Transition: duration-500.
Card contents (top to bottom):

Pill tag badge (service category)
64x64 rounded image icon (w-16 h-16 rounded-xl overflow-hidden)
Title: text-xl font-light
Description: text-foreground/50 text-sm

"Learn more" link: text-foreground/40, hover brightens + arrow translates right

Populate cards from company services data (first 3 services).

SECTION 3 -- Chess Layout 1 (image-left, text-right)
Component: ChessSection.tsx with direction="image-left"
Layout: max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-8 md:gap-16 items-stretch. Padding: py-16 md:py-28 px-6 md:px-10.

Left -- Image/Video block:
Container: rounded-2xl overflow-hidden, aspect-[4/3] on mobile, full height on desktop (min-h-[500px])
Image/video: absolute inset-0 w-full h-full object-cover, autoPlay muted loop playsInline
Framer Motion: scale 0.96 to 1 + fade in, duration: 0.8

Right -- Text block:
Tag: Arrow icon + section label
H2: heading with italic serif. Size: clamp(1.8rem,3.5vw,3rem)
Description paragraph
Stats row: two stat items -- value is text-3xl font-light, label is text-xs tracking-[0.15em] uppercase text-foreground/40
CTA button: gradient pill button

SECTION 4 -- Chess Layout 2 (text-left, image-right)
Same ChessSection component with direction="image-right"
Mirror layout of Section 3 with different content.

SECTION 5 -- Numbers / Metrics (video background)
Component: NumbersSection.tsx
Full-width background with image or gradient.
Overlay: semi-transparent background
Background watermark text: in font-display, size clamp(8rem,25vw,20rem), opacity foreground/[0.02]

Header (centered):
Pill badge
H2: heading with italic second line. Size: clamp(2rem,4.5vw,3.8rem)

Metrics grid: grid grid-cols-2 md:grid-cols-4 gap-px with bg-foreground/[0.06] rounded-2xl overflow-hidden border border-foreground/[0.08]. Each cell: bg-background p-8 md:p-12 text-center.
Animated counting numbers (on scroll into view, 1600ms duration, 40 steps).
Value: clamp(2.5rem,5vw,4.5rem) font-light. Label: text-sm font-medium text-foreground/70. Sublabel: text-xs text-foreground/30.

Use company metrics/stats if available, otherwise generate relevant industry metrics.

SECTION 6 -- Testimonials (3-card grid)
Component: TestimonialsSection.tsx
Layout: Same as features -- max-w-7xl mx-auto, py-24 md:py-36

Header:
Arrow + "Testimonials" tag
H2: heading with italic accent line

3 testimonial cards (grid grid-cols-1 md:grid-cols-3 gap-6):
Each card: rounded-2xl border border-foreground/[0.08] bg-foreground/[0.03] p-8 md:p-10 flex flex-col justify-between
Decorative quote mark: absolute top-6 right-8 text-foreground/[0.06] text-7xl font-display
Quote text: text-foreground/70 text-[15px] leading-relaxed
Avatar circle: w-10 h-10 rounded-full with the signature gradient, showing first initial letter
Name: text-sm font-medium, title/company: text-xs text-foreground/40

Populate from company testimonials data. If fewer than 3, show what's available.

SECTION 7 -- CTA + Footer
Component: CTASection.tsx

Background: use company hero image with opacity-60, or gradient fallback.
Top gradient fade: absolute inset-x-0 top-0 h-60 bg-gradient-to-b from-background to-transparent z-[1]
Gradient orbs: Two decorative blurred circles (bottom-left 500px blue, top-right 400px gold) at 4% opacity

CTA content (centered, z-10, max-w-4xl):
Pill badge: "Get Started"
H2: call-to-action heading -- size clamp(2.2rem,5vw,4.5rem)
Description paragraph
Two buttons: primary (gradient pill) + secondary (solid white bg: text-background bg-foreground)
Framer Motion fade-up, duration 0.7

Footer strip (inside same section):
mt-28 md:mt-40 pt-8 border-t border-foreground/[0.08]
Left: Company name/logo (text-2xl font-bold)
Center: nav links -- text-foreground/40 text-xs tracking-[0.15em] uppercase
Right: copyright -- text-foreground/30

Key Dependencies: framer-motion, hls.js, lucide-react, tailwindcss-animate

Tailwind Config Extras:
fontFamily: { sans: ["'Geist'", "sans-serif"], display: ["'Gilda Display'", "serif"] }
Marquee keyframe: "0%": { transform: "translateX(0)" }, "100%": { transform: "translateX(-50%)" } -- animation: marquee 20s linear infinite
