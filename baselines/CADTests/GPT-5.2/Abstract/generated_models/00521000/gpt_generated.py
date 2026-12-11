import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_d = 40.0
        ring_width = 4.0          # small radial thickness of ring wall
        height = 3.0              # small axial width/height of ring
    
        inner_d = outer_d - 2.0 * ring_width
    
        hole_d = 2.0              # smaller than ring_width as requested (2 < 4)
        hole_r = (outer_d / 2.0 + inner_d / 2.0) / 2.0  # mid-wall radius
        hole_angles_deg = [90.0, 210.0, 330.0]          # 120° apart => triangular formation
    
        # --- Step 1: Create ring as outer cylinder minus inner cylinder ---
        ring = (
            cq.Workplane("XY")
            .circle(outer_d / 2.0)
            .circle(inner_d / 2.0)
            .extrude(height)
        )
    
        # --- Step 2: Add three small through-holes in a triangular formation ---
        pts = [
            (hole_r * math.cos(math.radians(a)), hole_r * math.sin(math.radians(a)))
            for a in hole_angles_deg
        ]
        result = (
            ring
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box (diameter in X/Y, height in Z)
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z expected {height}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume check: ring volume minus 3 hole volumes
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
        ring_vol = math.pi * height * (outer_r**2 - inner_r**2)
        holes_vol = 3.0 * math.pi * height * (hole_d / 2.0) ** 2
        expected_vol = ring_vol - holes_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Cylindrical faces:
        # - outer cylindrical wall: 1
        # - inner cylindrical wall: 1
        # - 3 cylindrical hole walls: 3
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces expected 5 (2 ring walls + 3 holes), got {cyl_faces}"
    
        # Ensure hole diameter is smaller than ring width (as specified)
        assert hole_d < ring_width, f"Hole diameter expected < ring width ({ring_width}), got hole_d={hole_d}"
    
        # Robust hole existence checks using containment:
        # For each hole center:
        #   - points along the hole axis should be outside the solid (void),
        #   - a small radial offset point should be inside the ring material.
        z_samples = [0.1 * height, 0.5 * height, 0.9 * height]
        eps_r = 0.6 * (hole_d / 2.0)  # offset less than hole radius would still be void; so use > hole radius
        eps_r = (hole_d / 2.0) + 0.4  # safely in material (given ring_width=4, hole_d=2)
    
        for (x, y) in pts:
            # Void along axis
            for z in z_samples:
                inside = solid.isInside((x, y, z), tolerance=1e-6)
                assert not inside, (
                    f"Hole void check expected point to be outside solid at ({x:.3f},{y:.3f},{z:.3f}); got inside={inside}"
                )
    
            # Nearby material check: move outward along radial direction from origin
            r = math.hypot(x, y)
            assert r > 1e-9, "Hole radius unexpectedly zero"
            ux, uy = x / r, y / r
            xm, ym = x + ux * eps_r, y + uy * eps_r
            inside_mat = solid.isInside((xm, ym, height / 2.0), tolerance=1e-6)
            assert inside_mat, (
                f"Material check expected point to be inside solid near hole at ({xm:.3f},{ym:.3f},{height/2.0:.3f}); got inside={inside_mat}"
            )
    
        # Symmetry / centering sanity: center of bounding box should be ~ (0,0,height/2)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, f"Center X/Y expected ~0, got ({cbb.x},{cbb.y})"
        assert abs(cbb.z - height / 2.0) < TOL, f"Center Z expected {height/2.0}, got {cbb.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521000/gpt_generated.stl')
