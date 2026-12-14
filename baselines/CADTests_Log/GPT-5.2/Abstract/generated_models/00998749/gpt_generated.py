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
        # Parameters (mm)
        inner_h = 40.0
        inner_w = 2.0 * inner_h  # width is twice height
        base_t = 4.0             # small depth/thickness for base
    
        wall_t = 3.0             # wall thickness
        wall_h = 30.0            # wall height above base
        inside_fillet_r = 1.0    # small rounded edge for inside corners of the wall
    
        # Derived sizes
        outer_w = inner_w + 2.0 * wall_t
        outer_h = inner_h + 2.0 * wall_t
    
        # -------------------------
        # Step 1: Base plate
        # -------------------------
        result = cq.Workplane("XY").rect(outer_w, outer_h).extrude(base_t)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = outer_w * outer_h * base_t
        print(f"[Step 1 - Base] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({outer_w:.2f},{outer_h:.2f},{base_t:.2f})")
        print(f"[Step 1 - Base] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb.xlen-outer_w)<1e-2 and abs(bb.ylen-outer_h)<1e-2 and abs(bb.zlen-base_t)<1e-2) else 'MISMATCH: base dimensions'}")
    
        # -------------------------
        # Step 2: Wall ring sketch on top, extrude up
        # (two concentric rectangles => a rectangular ring)
        # -------------------------
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(outer_w, outer_h)     # outer boundary
            .rect(inner_w, inner_h)     # inner boundary (hole in the sketch)
            .extrude(wall_h)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # expected volume = base + ring*height
        ring_area = (outer_w * outer_h) - (inner_w * inner_h)
        expected_vol = (outer_w * outer_h * base_t) + (ring_area * wall_h)
        print(f"[Step 2 - Walls extrude] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected Z~{(base_t+wall_h):.2f}")
        print(f"[Step 2 - Walls extrude] Volume={vol:.2f} expected~{expected_vol:.2f}")
        print(f"[Step 2 - Walls extrude] Faces={result.faces().size()} (expected > 6)")
        print(f"[Step 2 - Walls extrude] PlanarFaces={result.faces('%Plane').size()}")
        print(f"[Step 2 - Walls extrude] {'PASS' if (abs(bb.zlen-(base_t+wall_h))<1e-2) else 'MISMATCH: overall height after wall extrude'}")
    
        # -------------------------
        # Step 3: Fillet the inside vertical edges (round inside corners)
        # Strategy: select vertical edges adjacent to the inner vertical faces.
        # Inner vertical faces are planar and perpendicular to Z (#Z).
        # We take those faces, then their vertical edges, then fillet.
        # -------------------------
        result = (
            result
            .faces("#Z")                 # all vertical planar faces (inner + outer)
            .edges("|Z")                 # vertical edges from those faces
            .fillet(inside_fillet_r)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        nonplanar_faces = result.faces("not(%Plane)").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Inside fillet] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f})")
        print(f"[Step 3 - Inside fillet] Volume={vol:.2f} (should be slightly less than Step 2 expected~{expected_vol:.2f})")
        print(f"[Step 3 - Inside fillet] NonPlanarFaces={nonplanar_faces} (expected > 0 due to fillets)")
        print(f"[Step 3 - Inside fillet] CylindricalFaces={cyl_faces} (fillets often create cylindrical faces; expected >= 0)")
        print(f"[Step 3 - Inside fillet] {'PASS' if nonplanar_faces > 0 else 'MISMATCH: fillet may not have applied'}")
    
        # -------------------------
        # Final object verification
        # -------------------------
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X size: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y size: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - (base_t + wall_h)) < TOL, f"Overall Z size: expected {base_t+wall_h}, got {bb.zlen}"
    
        # Centering checks (should be centered around XY origin; Z from 0..(base+wall))
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected ~0, got {cbb.y}"
        assert abs(cbb.z - (base_t + wall_h) / 2.0) < TOL, f"CenterOfBoundBox Z: expected {(base_t+wall_h)/2.0}, got {cbb.z}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Should have an open cavity (line shot from above center should hit top rim then bottom inside base)
        # If the box is open, a line down the Z axis through (0,0,...) should intersect at least 2 faces.
        faces_hit = solid.facesIntersectedByLine((0, 0, base_t + wall_h + 1.0), (0, 0, -1.0))
        assert len(faces_hit) >= 2, f"Open cavity check: expected >=2 intersected faces along centerline, got {len(faces_hit)}"
    
        # Volume sanity (fillet reduces volume a bit; allow a few percent)
        ring_area = (outer_w * outer_h) - (inner_w * inner_h)
        nominal_vol = (outer_w * outer_h * base_t) + (ring_area * wall_h)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - nominal_vol) / nominal_vol
        assert rel_err < 0.08, f"Volume: expected within 8% of nominal {nominal_vol:.2f}, got {actual_vol:.2f} (rel_err={rel_err:.3f})"
    
        # Fillet existence: should create some non-planar faces
        nonplanar_faces = result.faces("not(%Plane)").size()
        assert nonplanar_faces > 0, f"Fillet check: expected non-planar faces > 0, got {nonplanar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998749/gpt_generated.stl')
