---
name: home-design
description: Use for home surveys, floor plans, residential layout reviews, kitchens, bathrooms, lighting, measured home models, interiors, furniture layouts, realistic finishes, or interactive 3D walkthroughs. Routes to Three.js, Sculta, Jolteon and Pascal guides.
---

# Home design

Start with the user's decision. For a sofa fit, check the footprint, access route and door swing. For a finish comparison, hold the camera, lighting and exposure fixed while changing one surface.

Read the smallest matching guide below. Follow links inside it relative to its own folder. Add another guide only when the task crosses disciplines. Check installed versions first. A guide does not install its application or connect an MCP server.

## Plan and model

- [Home survey](references/home-survey/guide.md) for reconciling drawings, photos and site measurements.
- [Interior schemes](references/interior-schemes/guide.md) for comparing room or whole-home options. Apply the residential review below before recommending one.
- [Lighting plan](references/lighting-planning/guide.md) for real fixtures, switching, task light and glare.
- [Bathroom planning](references/bathroom-planning/guide.md) for fixtures, drainage, ventilation and wet zones.
- [Kitchen planning](references/kitchen-planning/guide.md) for appliances, services, work surfaces and cabinetry.
- [Residential space planning](references/space-planning-residential/guide.md) for zoning, Indian housing references and circulation. Confirm local requirements separately.
- [Furniture fit](references/sg-space-planning/guide.md) for testing alternative footprints. Replace Singapore assumptions with measured dimensions and local constraints.
- [Layout clearances](references/layout-clearances/guide.md) for door swings and routes. Check privacy separately from seated and standing eye heights.
- [Room layout and furniture](references/interior-design-expert/guide.md) for circulation, scale, palettes and lighting intent. Check local requirements before relying on clearance advice.
- [Sculta](references/sculta/guide.md) for precise solid geometry, custom fittings and mesh export.
- [Pascal](references/pascal-3d/guide.md) for editing an architectural scene when the local editor and MCP connection are available.
- [Jolteon](references/jolteon/guide.md) for headless inspection, still renders and material comparisons.

Keep site measurements, drawing dimensions and estimates separate. Record units and sources. Model fixed construction before movable furniture and flag missing measurements that could change a fit. Keep private photos and addresses in the local project.

## Residential review

For this family, test four adults sharing the home, including two around 60. Confirm individual routines and mobility needs. For other households, use their brief. A critic may reject any detail or every scheme, including the favourite. Show who encounters the problem, where and when, and the smallest change or measurement that would resolve it.

- Walk the morning rush. Have two people get ready while others pass. Trace bathing, drying, clothes, dressing, mirror light, grooming, laundry and breakfast. Check space to sit, set things down and change in private.
- Check sightlines both ways between the hall and each pillow, then from the entrance and common seats to dressing and bathroom areas. Test partly open doors, mirrors and night lighting.
- Draw full door sweeps including handles. Open wardrobes, drawers and appliances alongside them. Allow for the person using each, a second person passing and a clear exit.
- Locate physical sockets, switches and controls on measured wall elevations. Test reach from the doorway, pillow, chair and worktop with furniture, plugs and cables in place. Keep cords off walking routes. Never assume hardware exists, moves or supports smart control. Label observed, proposed and unknown items separately. Have local professionals verify electrical and wet-area safety.
- Test aging in place. Walk the night route to the toilet, checking glare, thresholds, slip risk, turning space and future support locations. Try seated reach and getting up without relying on loose furniture.
- Assign daily and bulky storage for all four. Simulate changing sheets, mopping corners, cleaning behind fixtures, reaching shutoffs and removing appliances for service. Flag inaccessible spaces.

## Run the layout checks

- Furniture fit uses Python 3.10+. In a virtual environment, run `python -m pip install PyYAML Pillow` for the checklist and image tools. For a measured room without a checklist, skip the traits scan. From `references/sg-space-planning`, adapt a copy of a bundled example with the room, door entry, furniture and use zones in metres. Run `python fit.py layout.json` on that copy. The fit check needs only the standard library.
- The clearance guide needs Git and Node.js 18+. Rig copies the guide alone. Clone the toolkit once into a new directory and run the audit from its root, where the tool and example plan live. Substitute an absolute plan path for the example when checking a real layout.

```sh
git clone https://github.com/gitkvash/home-design-toolkit.git
cd home-design-toolkit
git checkout --detach 2ca7137941d76d97e4b5c0be0e9adbf887f15bf9
node tools/clash-audit/audit.mjs examples/example-flat/plan.json
```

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
