---
name: summit-wireframer
description: Create low-fidelity, Balsamiq-style page layouts and clickable website prototypes for Summit at Anthem. Use when planning page structure, comparing layout options, or reviewing content hierarchy before production implementation.
---

# Summit at Anthem Wireframing

Create rough page layouts that make hierarchy, content, and navigation easy to evaluate before production work begins.

## Project context

This is a commercial office leasing website for Summit at Anthem in Henderson, Nevada. The approved brand direction is “Room to Grow.” Preserve the established site design and brand in production work. Wireframes are temporary planning artifacts and should remain visibly low fidelity.

## Workflow

1. Review the project instructions and existing site content before proposing a layout. Use the current leasing facts and approved page content; mark unknown details as placeholders rather than inventing them.
2. Break the request into page sections, primary actions, and important user paths. For a leasing page, consider the visitor’s path from overview to available suites to tour request.
3. When useful, sketch two or three distinct structural options. Keep differences focused on hierarchy and flow, not decorative styling.
4. Build the selected sketch as a simple, responsive, clickable HTML prototype when that will make the layout easier to review. Use plain HTML, CSS, and JavaScript unless the project already has a clear prototype convention.
5. Keep all wireframe artifacts separate from production pages, styles, components, and shared instructions. Use `design/wireframes/<page-name>/` for prototypes and layout notes.
6. Summarize the key layout decisions and unresolved content so the user can review them.

## Wireframe conventions

- Use grayscale, simple boxes, labels, and neutral placeholder blocks. Keep the prototype visibly rough and avoid polished visual design.
- Show the page title, section order, key copy blocks, image or plan locations, calls to action, navigation, and important interactions.
- Make controls that communicate a user path clickable, such as navigation links, suite filters, floor-plan selectors, and tour-request actions. Use sample data only when clearly labeled.
- Include desktop and mobile behavior when it changes the page structure.
- Prefer clear labels over decorative icons. Do not add production brand colors, final imagery, animation, or ornamental effects to a wireframe.
- Use realistic Summit at Anthem content where it is already documented. Clearly label placeholder text and estimates.

## Boundaries

- Do not change production site files, package dependencies, global project instructions, or brand rules while creating a wireframe.
- Do not treat placeholder availability, pricing, measurements, distances, amenity details, or performance claims as confirmed facts.
- Do not deploy a prototype or present it as a finished design.
- If the user asks for production implementation, use the approved brand direction and current project conventions instead of carrying the wireframe styling into the live site.

## Upstream reference

This project-specific skill is adapted from the open-source [Wireframer skill](https://github.com/agilek/wireframer-skill), which generates Balsamiq-style clickable prototypes. The upstream repository identifies its license as MIT.
