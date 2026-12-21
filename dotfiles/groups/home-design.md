---
name: home-design
description: Use for floor plans, measured home models, interiors, furniture layouts, realistic finishes, or interactive 3D walkthroughs. Routes to Three.js, Sculta, Jolteon and Pascal guides.
---

# Home design

Start with the user's decision. For a sofa fit, check the footprint, access route and door swing. For a finish comparison, hold the camera, lighting and exposure fixed while changing one surface.

Read the smallest matching guide below. Follow links inside it relative to its own folder. Add another guide only when the task crosses disciplines. Check installed versions first. A guide does not install its application or connect an MCP server.

## Plan and model

- [Residential space planning](references/space-planning-residential/guide.md) for zoning, Indian housing references and circulation. Confirm local requirements separately.
- [Furniture fit](references/sg-space-planning/guide.md) for testing alternative footprints. Replace Singapore assumptions with measured dimensions and local constraints.
- [Layout clearances](references/layout-clearances/guide.md) for door swings and routes. The [audit tool](https://github.com/gitkvash/home-design-toolkit/tree/2ca7137941d76d97e4b5c0be0e9adbf887f15bf9/tools/clash-audit) lives outside the guide. Check privacy separately from seated and standing eye heights.
- [Room layout and furniture](references/interior-design-expert/guide.md) for circulation, scale, palettes and lighting intent. Check local requirements before relying on clearance advice.
- [Sculta](references/sculta/guide.md) for precise solid geometry, custom fittings and mesh export.
- [Pascal](references/pascal-3d/guide.md) for editing an architectural scene when the local editor and MCP connection are available.
- [Jolteon](references/jolteon/guide.md) for headless inspection, still renders and material comparisons.

Keep site measurements, drawing dimensions and estimates separate. Record units and sources. Model fixed construction before movable furniture and flag missing measurements that could change a fit. Keep private photos and addresses in the local project.

## Three.js walkthrough

- [Lighting](references/threejs-lighting/guide.md) for daylight, fixtures and shadows.
- [Materials](references/threejs-materials/guide.md) for glass, metal, stone and paint response.
- [Textures](references/threejs-textures/guide.md) for tile scale, wood grain, UVs and colour spaces.
- [Interaction](references/threejs-interaction/guide.md) for picking, camera controls and object selection.
- [Movement](references/threejs-gameplay-systems/guide.md) for collision, stairs and player controls.
- [Graphics pipeline](references/threejs-aaa-graphics-builder/guide.md) for coordinating realism across the scene.
- [Postprocessing](references/threejs-postprocessing/guide.md) for final image effects.
- [Profiler](references/threejs-debug-profiler/guide.md) for diagnosing a rendering issue or measuring frame time.
- [Performance](references/threejs-performance/guide.md) for reducing draw calls, texture memory and render cost.

Check the project's Three.js revision before adopting an example. Verify changes from eye level and in plan view. Compare against a known dimension or reference photo and report what remains approximate.
