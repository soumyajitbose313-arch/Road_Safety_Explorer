# Overview page and README plan

## Purpose

Help a portfolio visitor understand the project, choose an analysis and reproduce it locally.
The landing page introduces the work. The three existing analysis pages remain the places to filter, compare and export data.

## Overview page

1. **Welcome panel:** project title, short purpose and native navigation buttons.
2. **Coverage panel:** state years and record count, listed-city coverage and reported mode count.
3. **Analysis cards:** one project question per page, its reporting period and an action to open it.
4. **Three findings:** a state snapshot leader, same-city accident change, and the largest mode share. Calculate all from the existing processed CSVs.
5. **Context expander:** overlaps, coverage gaps, missing values, count/risk distinction and source documentation limits.

### Design and motion

- Reuse the dashboard's teal palette, soft backdrop, icons and rounded panels.
- Use a stronger welcome panel and clear navigation cards rather than adding charts that repeat the analysis pages.
- Animate entry to each page with a 420–480 ms fade and small vertical movement.
- Keep filter reruns in the same keyed page container, avoiding repeated page-entry animation.
- Give interactive cards and buttons brief hover/focus transitions.
- Disable decorative movement when the browser reports a reduced-motion preference.
- Keep page navigation native to Streamlit. No browser DOM scripts or external animation dependencies.

## README structure

1. Project title, purpose and overview screenshot.
2. Project questions and dashboard page guide.
3. Actual screenshots from all four pages, plus a mode heatmap view.
4. Features and technology stack.
5. Local installation and run instructions.
6. Repository structure and notebook execution order.
7. Raw sources, processed schemas, observation counts and coverage.
8. Calculated findings with numerator, denominator, period and scope.
9. Metric definitions and practical limitations.
10. Notes for publishing: add original publication URLs and confirm data redistribution terms before public release.

## Screenshot plan

- Capture the actual running Streamlit app, with default datasets and all-place selections.
- Use a browser view without unrelated browser tabs or desktop applications.
- Save screenshots in `assets/screenshots/` and link them with relative paths in the README.
- Capture Overview, State trends, City comparison, Fatalities by mode and a heatmap detail.
- Do not create simulated screenshots or replace missing captures with fabricated images.

## Completion checks

- All four pages render and native landing-page navigation works.
- Overview numbers match the processed datasets; no state and city totals are combined.
- Existing page filters, charts and downloads continue working.
- README setup steps match actual file and notebook names.
- Screenshot links resolve to saved image files and show the completed interface.
- Source datasets and notebooks retain their original contents.
