import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 20.0      # mm
        height       = 30.0      # mm
        hole_radius  = 1.0       # mm  (very small)
    
        # ----------------------------------------------------------------
        # Step 1: Draw outer circle and positively extrude → outer cylinder
        # ----------------------------------------------------------------
        result = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_step1 = math.pi * outer_radius**2 * height
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: "
              f"x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: "
              f"x={2*outer_radius:.3f}, y={2*outer_radius:.3f}, z={height:.3f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.4f}  "
              f"Expected: {expected_vol_step1:.4f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count}  "
              f"(expected 3: top, bottom, curved side)")
        print(f"[Step 1 - Outer Cylinder] Cylindrical faces: {cyl_faces}  "
              f"(expected 1)")
        bbox_ok = (abs(bb.xlen - 2*outer_radius) < 0.01 and
                   abs(bb.ylen - 2*outer_radius) < 0.01 and
                   abs(bb.zlen - height) < 0.01)
        vol_ok   = abs(vol - expected_vol_step1) / expected_vol_step1 < 0.01
        print(f"[Step 1 - Outer Cylinder] BBox check: "
              f"{'PASS' if bbox_ok else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Volume check: "
              f"{'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Face count check: "
              f"{'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Step 2: Draw a very small circle and negatively extrude → hole
        # ----------------------------------------------------------------
        # Select the top face, set workplane, draw small circle, cut through
        result = (
            result
            .faces(">Z").workplane()
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2       = result.val().BoundingBox()
        vol2      = result.val().Volume()
        hole_vol  = math.pi * hole_radius**2 * height
        expected_vol_step2 = expected_vol_step1 - hole_vol
        face_count2 = result.faces().size()
        cyl_faces2  = result.faces("%Cylinder").size()
        circ_edges  = result.edges("%Circle").size()
        print(f"\n[Step 2 - Small Hole] BoundingBox: "
              f"x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Small Hole] Expected BBox (unchanged): "
              f"x={2*outer_radius:.3f}, y={2*outer_radius:.3f}, z={height:.3f}")
        print(f"[Step 2 - Small Hole] Volume: {vol2:.4f}  "
              f"Expected: {expected_vol_step2:.4f}")
        print(f"[Step 2 - Small Hole] Face count: {face_count2}  "
              f"(expected 4: top, bottom, outer curved, inner curved)")
        print(f"[Step 2 - Small Hole] Cylindrical faces: {cyl_faces2}  "
              f"(expected 2: outer + inner hole)")
        print(f"[Step 2 - Small Hole] Circular edges: {circ_edges}  "
              f"(expected 4: top outer, bottom outer, top hole, bottom hole)")
        bbox_ok2 = (abs(bb2.xlen - 2*outer_radius) < 0.01 and
                    abs(bb2.ylen - 2*outer_radius) < 0.01 and
                    abs(bb2.zlen - height) < 0.01)
        vol_ok2  = abs(vol2 - expected_vol_step2) / expected_vol_step2 < 0.01
        print(f"[Step 2 - Small Hole] BBox check: "
              f"{'PASS' if bbox_ok2 else 'MISMATCH'}")
        print(f"[Step 2 - Small Hole] Volume check: "
              f"{'PASS' if vol_ok2 else 'MISMATCH'}")
        print(f"[Step 2 - Small Hole] Face count check: "
              f"{'PASS' if face_count2 == 4 else 'MISMATCH'}")
        print(f"[Step 2 - Small Hole] Cylindrical face check: "
              f"{'PASS' if cyl_faces2 == 2 else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Verify hole is a through-hole: probe along Z axis at (0,0)
        # ----------------------------------------------------------------
        solid = result.val()
        # A point at the center of the hole mid-height should be OUTSIDE the solid
        hole_center_mid = (0.0, 0.0, height / 2.0)
        inside_hole = solid.isInside(hole_center_mid)
        print(f"\n[Step 2 - Hole Probe] Point {hole_center_mid} inside solid: "
              f"{inside_hole}  (expected False — it's inside the hole)")
        # A point at outer_radius/2 at mid-height should be INSIDE the solid
        outer_mid = (outer_radius / 2.0, 0.0, height / 2.0)
        inside_outer = solid.isInside(outer_mid)
        print(f"[Step 2 - Hole Probe] Point {outer_mid} inside solid: "
              f"{inside_outer}  (expected True — inside the cylinder wall)")
        print(f"[Step 2 - Hole Probe] Hole probe: "
              f"{'PASS' if not inside_hole and inside_outer else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Final object verification
        # ----------------------------------------------------------------
        TOL = 0.01
    
        # Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - 2*outer_radius) < TOL, \
            f"BBox X: expected {2*outer_radius}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - 2*outer_radius) < TOL, \
            f"BBox Y: expected {2*outer_radius}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb_f.zlen}"
    
        # Volume: outer cylinder minus small hole
        vol_f          = result.val().Volume()
        expected_vol_f = math.pi * outer_radius**2 * height \
                       - math.pi * hole_radius**2 * height
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.01, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Face counts
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Circular edge count
        assert result.edges("%Circle").size() == 4, \
            f"Circular edges: expected 4, got {result.edges('%Circle').size()}"
    
        # Hole is a through-hole (center of hole is outside the solid)
        assert not result.val().isInside((0.0, 0.0, height / 2.0)), \
            "Hole center should be outside the solid (through-hole)"
    
        # Cylinder wall material exists at mid-radius
        assert result.val().isInside((outer_radius / 2.0, 0.0, height / 2.0)), \
            "Mid-radius point should be inside the solid (cylinder wall)"
    
        # Hole radius is much smaller than outer radius
        assert hole_radius / outer_radius < 0.1, \
            f"Hole should be very small: ratio={hole_radius/outer_radius:.3f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520776/gpt_generated.stl')
