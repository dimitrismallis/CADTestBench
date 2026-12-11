import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _right_trapezoid_wire(wp: cq.Workplane, h: float, b_bottom: float, b_top: float) -> cq.Workplane:
        """
        Create a *right* trapezoid (one vertical leg) as a closed wire on the given workplane.
    
        Geometry in XY:
          - left leg vertical at x = -b_bottom/2
          - bottom base length = b_bottom at y = -h/2
          - top base length = b_top at y = +h/2
          - right side is slanted
    
        Returns a Workplane with the closed wire on the stack.
        """
        xL = -b_bottom / 2.0
        xR_bot = +b_bottom / 2.0
        xR_top = xL + b_top  # ensures left leg is vertical (right trapezoid)
    
        yB = -h / 2.0
        yT = +h / 2.0
    
        return (
            wp.moveTo(xL, yB)
            .lineTo(xR_bot, yB)
            .lineTo(xR_top, yT)
            .lineTo(xL, yT)
            .close()
        )
    
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # -------------------------
        # Parameters
        # -------------------------
        # Main trapezoid (taller)
        h1 = 30.0
        b1_bottom = 60.0
        b1_top = 40.0
        extrude1 = 25.0
    
        # Secondary trapezoid (slightly larger footprint, much thinner)
        h2 = 34.0
        b2_bottom = 66.0
        b2_top = 44.0
        extrude2 = 6.0
    
        # Small overlap epsilon to guarantee boolean fuse succeeds (mm)
        eps_overlap = 0.05
    
        # -------------------------
        # Step 1: Create and extrude the first right trapezoid
        # -------------------------
        trap1 = _right_trapezoid_wire(cq.Workplane("XY"), h1, b1_bottom, b1_top).extrude(extrude1)
    
        # --- Debug: Step 1 ---
        s1 = trap1.val()
        bb1 = s1.BoundingBox()
        area1 = (b1_bottom + b1_top) * 0.5 * h1
        expected_vol1 = area1 * extrude1
        print("[Step 1 - Main trapezoid extruded]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"  Expected approx ylen ~ {h1:.3f}, zlen ~ {extrude1:.3f}")
        print(f"  Volume: {s1.Volume():.3f} | Expected ~ {expected_vol1:.3f}")
        print(f"  Faces: {trap1.faces().size()} | Planar faces: {trap1.faces('%Plane').size()}")
        print(f"  PASS? {('PASS' if abs(bb1.ylen - h1) < 1e-6 and abs(bb1.zlen - extrude1) < 1e-6 else 'MISMATCH')}")
    
        # -------------------------
        # Step 2: Create and extrude the second right trapezoid (thin)
        # -------------------------
        trap2 = _right_trapezoid_wire(cq.Workplane("XY"), h2, b2_bottom, b2_top).extrude(extrude2)
    
        # --- Debug: Step 2 ---
        s2 = trap2.val()
        bb2 = s2.BoundingBox()
        area2 = (b2_bottom + b2_top) * 0.5 * h2
        expected_vol2 = area2 * extrude2
        print("[Step 2 - Secondary trapezoid extruded]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"  Expected approx ylen ~ {h2:.3f}, zlen ~ {extrude2:.3f}")
        print(f"  Volume: {s2.Volume():.3f} | Expected ~ {expected_vol2:.3f}")
        print(f"  Faces: {trap2.faces().size()} | Planar faces: {trap2.faces('%Plane').size()}")
        print(f"  PASS? {('PASS' if abs(bb2.ylen - h2) < 1e-6 and abs(bb2.zlen - extrude2) < 1e-6 else 'MISMATCH')}")
    
        # -------------------------
        # Step 3: Attach second to one side of the first (union)
        # We "attach" on +X side, but push it in by eps_overlap to ensure intersection.
        # -------------------------
        # Align so that trap2's xmin sits at trap1's xmax, then overlap by eps_overlap.
        dx = (bb1.xmax - bb2.xmin) - eps_overlap
        dy = 0.0
        dz = 0.0
        trap2_pos = trap2.translate((dx, dy, dz))
    
        # Union into final (now should fuse to a single solid)
        result = trap1.union(trap2_pos)
    
        # --- Debug: Step 3 ---
        sf = result.val()
        bbf = sf.BoundingBox()
        volf = sf.Volume()
        print("[Step 3 - Union (attached on +X side with overlap epsilon)]")
        print(f"  Overlap epsilon: {eps_overlap:.3f} mm")
        print(f"  Translation applied to secondary: dx={dx:.3f}, dy={dy:.3f}, dz={dz:.3f}")
        print(f"  Final BoundingBox (xlen,ylen,zlen): ({bbf.xlen:.3f}, {bbf.ylen:.3f}, {bbf.zlen:.3f})")
        print(f"  Final Volume: {volf:.3f} | Upper bound (no overlap) ~ {(expected_vol1 + expected_vol2):.3f}")
        print(f"  Faces total: {result.faces().size()} | Planar faces: {result.faces('%Plane').size()}")
        print(f"  Solids: {result.solids().size()}")
        print(f"  PASS? {('PASS' if result.solids().size() == 1 and volf > s1.Volume() else 'MISMATCH')}")
    
        # -------------------------
        # --- Final object verification ---
        # -------------------------
        assert result.solids().size() == 1, f"Expected 1 solid after union, got {result.solids().size()}"
    
        # Main is substantially taller than secondary
        assert extrude1 > 3.0 * extrude2, f"Expected main extrude >> secondary (extrude1={extrude1}, extrude2={extrude2})"
    
        # Secondary footprint is slightly larger than main footprint
        assert h2 > h1, f"Expected secondary trapezoid height larger than main (h2={h2}, h1={h1})"
        assert b2_bottom > b1_bottom and b2_top > b1_top, (
            f"Expected secondary bases larger (b2_bottom={b2_bottom}, b1_bottom={b1_bottom}, "
            f"b2_top={b2_top}, b1_top={b1_top})"
        )
    
        # Final Z extent should match the taller body (both start at z=0)
        bbf = result.val().BoundingBox()
        assert abs(bbf.zmin - 0.0) < TOL, f"Expected zmin ~ 0, got {bbf.zmin}"
        assert abs(bbf.zlen - extrude1) < TOL, f"Expected final zlen {extrude1}, got {bbf.zlen}"
    
        # Volume should be close to sum minus a small overlap volume.
        # Overlap is small (eps_overlap times ~height times ~extrude2 order), so allow small relative error.
        expected_upper = expected_vol1 + expected_vol2
        actual = result.val().Volume()
        assert actual < expected_upper, f"Expected volume less than no-overlap sum {expected_upper:.3f}, got {actual:.3f}"
        # generous but bounded: must still be near the upper bound
        rel_drop = (expected_upper - actual) / expected_upper
        assert rel_drop < 0.02, (
            f"Expected only a small overlap volume; volume drop too large. "
            f"No-overlap={expected_upper:.3f}, actual={actual:.3f}, rel_drop={rel_drop:.3%}"
        )
    
        # Ensure no cylindrical faces (pure prismatic shapes)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
        assert result.faces("%Plane").size() >= 10, (
            f"Expected many planar faces for two prisms unioned, got {result.faces('%Plane').size()}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00523882/gpt_generated.stl')
