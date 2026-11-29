# Interface design standard

Primary reference: AI Photo Defense, specifically its actual Essential, Professional and Technical screenshots, docs/design/PART3_DESIGN.md, docs/design/REVIEW.md, and crates/desktop/src/theme.rs. The application is still a browser-based local lab, not a native Iced executable.

The interface follows the reference's desktop utility language: compact File/View/Tools/Help menus, small toolbar, workspace and appearance selectors, Graphite and Paper themes, 11–13 px system typography, one blue accent, 1 px separators, 2 px control radius. No oversized brand banner, decorative cards, gradients, glow, shadows, simulated instruments, or marketing-style headings.

Essential uses a horizontal task strip and single work surface. Professional retains navigator, center inspection workspace, optional inspector and event log. Technical uses a two-pane analysis layout, denser monospaced tables and taller log. All modes preserve the current case and available actions; appearance and workspace selections are session-local. Menus are functional; Escape and outside click close them.

Real evidence and track data drive the interface. Capture running application views in both themes and all modes; do not use mockups as validation. Review screenshots at 1440×1000, 1024×768 and mobile. Accessibility and physical host testing are release gates. No AI Photo Defense branding or imagery is copied.
