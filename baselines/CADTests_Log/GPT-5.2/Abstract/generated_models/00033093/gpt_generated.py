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
        L = 80.0         # plate length in X
        W = 50.0         # plate width in Y
        T = 6.0          # thickness in Z
    
        hole_d = 6.0     # hole diameter
        hole_r = hole_d / 2.0
    
        # Hole placement: symmetric about Y axis, and slightly offset from the X centerline (y=0)
        hole_x = 20.0    # +/- X offset from center
        hole_y = 6.0     # slight +Y offset from centerline
    
        TOL = 1e-2
    
        # --- Step 1: Sketch rectangle and extrude into a plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = L * W * T
        print("[Step 1 - Plate] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) | Expected: ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Plate] Volume: {vol1:.2f} | Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Plate] Faces: {result.faces().size()} | Expected: 6")
        print(f"[Step 1 - Plate] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL and abs(vol1-expected_vol1)/expected_vol1 < 1e-6) else 'MISMATCH'}")
    
        # --- Step 2: Cut two symmetric circular through-holes ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x, hole_y), (-hole_x, hole_y)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        hole_vol = 2.0 * (math.pi * hole_r**2 * T)
        expected_vol2 = expected_vol1 - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        c2 = solid2.Center()
        print("[Step 2 - Holes] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) | Expected unchanged: ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Holes] Volume: {vol2:.2f} | Expected: {expected_vol2:.2f} (plate - 2 cylindrical holes)")
        print(f"[Step 2 - Holes] Center (x,y,z): ({c2.x:.4f}, {c2.y:.4f}, {c2.z:.4f}) | Y should be negative due to holes at +Y")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} | Expected: 2 (one per through-hole)")
        print(f"[Step 2 - Holes] Circular edges: {circ_edges} | Expected: >= 4 (top+bottom circles per hole)")
        print(f"[Step 2 - Holes] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-T)<TOL and abs(vol2-expected_vol2)/expected_vol2 < 0.02 and cyl_faces==2) else 'MISMATCH'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
        c = final_solid.Center()
    
        # Overall size checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Center checks:
        # X symmetry should remain (holes at +/-hole_x), Z should be mid-thickness, Y shifts negative due to holes at +Y
        assert abs(c.x - 0.0) < 1e-6, f"Center X: expected 0 (symmetry), got {c.x}"
        assert abs(c.z - (T/2.0)) < TOL, f"Center Z: expected {T/2.0}, got {c.z}"
    
        # Expected Y center of mass shift for "plate minus holes":
        # Plate COM at y=0. Each removed hole has centroid at y=hole_y.
        # Composite centroid: y = (0*Vplate - hole_y*Vholes_total) / (Vplate - Vholes_total)
        V_plate = expected_vol1
        V_holes = hole_vol
        expected_cy = (0.0 * V_plate - hole_y * V_holes) / (V_plate - V_holes)
        assert c.y < 0.0, f"Center Y sign: expected negative (holes at +Y), got {c.y}"
        assert abs(c.y - expected_cy) < 2e-3, f"Center Y: expected ~{expected_cy}, got {c.y}"
    
        # Hole-related topological checks
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == 2, f"Cylindrical faces: expected 2 (two through-holes), got {cyl_faces_final}"
    
        # Volume check (allow small kernel tolerance)
        expected_final_vol = expected_vol2
        rel_err = abs(vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_final_vol}, got {vol} (rel err {rel_err:.4f})"
    
        # Geometric "hole exists" checks: a point on each hole axis should NOT be inside the solid
        assert not final_solid.isInside(( hole_x, hole_y, T/2.0), tolerance=1e-6), \
            "Hole check (+x): expected point at hole center to be outside (void), but it is inside solid"
        assert not final_solid.isInside((-hole_x, hole_y, T/2.0), tolerance=1e-6), \
            "Hole check (-x): expected point at hole center to be outside (void), but it is inside solid"
    
        # Ensure material exists at mirrored Y (away from hole centerline), for the same X positions
        assert final_solid.isInside(( hole_x, -hole_y, T/2.0), tolerance=1e-6), \
            "Offset check: expected material at mirrored Y (away from hole), but point is not inside solid"
        assert final_solid.isInside((-hole_x, -hole_y, T/2.0), tolerance=1e-6), \
            "Offset check: expected material at mirrored Y (away from hole), but point is not inside solid"
    
        # Planar faces sanity
        assert result.faces("%Plane").size() >= 6, f"Planar faces: expected >= 6, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00033093/gpt_generated.stl')
