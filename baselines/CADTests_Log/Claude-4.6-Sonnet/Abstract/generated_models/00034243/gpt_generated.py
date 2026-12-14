import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ── Parameters ──────────────────────────────────────────────────────────
        cyl_radius   = 20.0   # mm  – radius of the main disc
        cyl_height   = 10.0   # mm  – height of the extrusion
        hole_diam    = 4.0    # mm  – diameter of each small hole
        hole_spacing = 12.0   # mm  – half-spacing (holes at ±12, ±12)
    
        # ── Step 1: Base cylinder (circle extruded) ──────────────────────────────
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count   = result.faces().size()
        cyl_faces    = result.faces("%Cylinder").size()
        plane_faces  = result.faces("%Plane").size()
    
        print(f"[Step 1 - Base Cylinder] BoundingBox: "
              f"x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Base Cylinder] Expected bbox: "
              f"x={2*cyl_radius:.1f}, y={2*cyl_radius:.1f}, z={cyl_height:.1f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.3f}  |  Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Base Cylinder] Total faces: {face_count}  "
              f"(Cylindrical: {cyl_faces}, Planar: {plane_faces})")
        print(f"[Step 1 - Base Cylinder] BBox PASS" if (
            abs(bb.xlen - 2*cyl_radius) < 0.01 and
            abs(bb.ylen - 2*cyl_radius) < 0.01 and
            abs(bb.zlen - cyl_height)   < 0.01
        ) else "[Step 1 - Base Cylinder] BBox MISMATCH")
        print(f"[Step 1 - Base Cylinder] Volume PASS" if
              abs(vol - expected_vol) / expected_vol < 0.01
              else "[Step 1 - Base Cylinder] Volume MISMATCH")
        print(f"[Step 1 - Base Cylinder] Faces PASS (3 faces: 1 curved + 2 flat)" if
              face_count == 3 else f"[Step 1 - Base Cylinder] Faces MISMATCH (got {face_count})")
    
        # ── Step 2: Four small through-holes in a square pattern ─────────────────
        # Holes at (±hole_spacing, ±hole_spacing) — 4 corners of a square
        result = (
            result
            .faces(">Z").workplane()
            .rect(2 * hole_spacing, 2 * hole_spacing, forConstruction=True)
            .vertices()
            .hole(hole_diam)
        )
    
        # --- Debug: Step 2 ---
        bb2       = result.val().BoundingBox()
        vol2      = result.val().Volume()
        hole_vol  = 4 * math.pi * (hole_diam / 2)**2 * cyl_height
        exp_vol2  = expected_vol - hole_vol
        face_cnt2 = result.faces().size()
        cyl_f2    = result.faces("%Cylinder").size()
        plane_f2  = result.faces("%Plane").size()
    
        print(f"\n[Step 2 - Four Holes] BoundingBox: "
              f"x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Four Holes] Volume: {vol2:.3f}  |  Expected ~{exp_vol2:.3f}")
        print(f"[Step 2 - Four Holes] Total faces: {face_cnt2}  "
              f"(Cylindrical: {cyl_f2}, Planar: {plane_f2})")
        print(f"[Step 2 - Four Holes] BBox unchanged PASS" if (
            abs(bb2.xlen - 2*cyl_radius) < 0.01 and
            abs(bb2.ylen - 2*cyl_radius) < 0.01 and
            abs(bb2.zlen - cyl_height)   < 0.01
        ) else "[Step 2 - Four Holes] BBox MISMATCH")
        print(f"[Step 2 - Four Holes] Volume PASS" if
              abs(vol2 - exp_vol2) / exp_vol2 < 0.01
              else "[Step 2 - Four Holes] Volume MISMATCH")
        # Expect: 1 outer cylinder + 4 inner cylinders + 2 annular flat faces = 7 faces
        print(f"[Step 2 - Four Holes] Cylindrical faces PASS (5 expected: 1 outer + 4 holes)" if
              cyl_f2 == 5 else f"[Step 2 - Four Holes] Cylindrical faces MISMATCH (got {cyl_f2})")
        print(f"[Step 2 - Four Holes] Planar faces PASS (2 expected: top + bottom annuli)" if
              plane_f2 == 2 else f"[Step 2 - Four Holes] Planar faces MISMATCH (got {plane_f2})")
    
        # ── Final object verification ─────────────────────────────────────────────
        TOL = 0.01
    
        # 1. Bounding box must still match the original cylinder extents
        final_bb = result.val().BoundingBox()
        assert abs(final_bb.xlen - 2*cyl_radius) < TOL, \
            f"X extent: expected {2*cyl_radius}, got {final_bb.xlen:.4f}"
        assert abs(final_bb.ylen - 2*cyl_radius) < TOL, \
            f"Y extent: expected {2*cyl_radius}, got {final_bb.ylen:.4f}"
        assert abs(final_bb.zlen - cyl_height) < TOL, \
            f"Z extent: expected {cyl_height}, got {final_bb.zlen:.4f}"
    
        # 2. Volume = cylinder minus 4 small holes
        final_vol    = result.val().Volume()
        expected_final_vol = math.pi * cyl_radius**2 * cyl_height \
                             - 4 * math.pi * (hole_diam/2)**2 * cyl_height
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {final_vol:.2f}"
    
        # 3. Cylindrical faces: 1 outer + 4 hole walls = 5
        assert result.faces("%Cylinder").size() == 5, \
            f"Cylindrical faces: expected 5, got {result.faces('%Cylinder').size()}"
    
        # 4. Planar faces: top annulus + bottom annulus = 2
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # 5. Total face count = 7 (1 outer cyl + 4 hole cyls + 2 flat)
        assert result.faces().size() == 7, \
            f"Total faces: expected 7, got {result.faces().size()}"
    
        # 6. Holes are inside the disc boundary — check hole centres are within radius
        hole_diag = math.sqrt(2) * hole_spacing   # distance from centre to hole centre
        assert hole_diag < cyl_radius, \
            (f"Hole centres at diagonal {hole_diag:.2f} mm must be inside "
             f"disc radius {cyl_radius:.2f} mm")
    
        # 7. Solid is centred at origin in X and Y
        centre = cq.Shape.centerOfMass(result.val())
        assert abs(centre.x) < TOL, f"Centre X: expected 0, got {centre.x:.4f}"
        assert abs(centre.y) < TOL, f"Centre Y: expected 0, got {centre.y:.4f}"
        assert abs(centre.z - cyl_height/2) < TOL, \
            f"Centre Z: expected {cyl_height/2}, got {centre.z:.4f}"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00034243/gpt_generated.stl')
