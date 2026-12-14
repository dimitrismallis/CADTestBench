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
        s = 60.0          # side length of equilateral triangle
        h = s * math.sqrt(3) / 2   # height ≈ 51.96
        depth = 10.0      # extrusion depth
    
        # Centroid at origin, apex pointing down
        apex_y = -h * 2 / 3          # ≈ -34.64
        top_y  =  h / 3              # ≈  17.32
    
        # Semicircle cutout: diameter = 2/3 * s = 40, radius = 20
        diam = 2.0 / 3.0 * s         # = 40
        r    = diam / 2.0            # = 20
    
        # The chord of the semicircle connects two points on the triangle sides.
        # At height y=0, the triangle half-width = r = 20 (chord endpoints at ±20, y=0).
        # The semicircle arc curves DOWNWARD (outward from triangle), replacing the sharp apex.
        # Arc midpoint at (0, -r) = (0, -20).
        p_right = ( r, 0.0)   # (20, 0)
        p_left  = (-r, 0.0)   # (-20, 0)
        arc_mid = (0.0, -r)   # (0, -20) — arc curves downward, replacing apex
    
        # Triangle vertices
        tl   = (-s/2, top_y)
        tr   = ( s/2, top_y)
    
        print(f"[Params] s={s}, h={h:.4f}, apex_y={apex_y:.4f}, top_y={top_y:.4f}")
        print(f"[Params] diam={diam}, r={r}")
        print(f"[Params] p_right={p_right}, p_left={p_left}, arc_mid={arc_mid}")
        print(f"[Params] tl={tl}, tr={tr}")
    
        # Profile area calculation:
        # The shape = upper trapezoid (y=0 to top_y) + lower semicircle (arc curves down to y=-r)
        # Trapezoid: parallel sides 2*r=40 (bottom) and s=60 (top), height=top_y
        trapezoid_area = (2*r + s) / 2 * top_y
        semi_area = math.pi * r**2 / 2
        profile_area = trapezoid_area + semi_area
        expected_vol = profile_area * depth
    
        print(f"\n[Params] Trapezoid area = {trapezoid_area:.4f}")
        print(f"[Params] Semicircle area = {semi_area:.4f}")
        print(f"[Params] Profile area = {profile_area:.4f}")
        print(f"[Params] Expected volume = {expected_vol:.4f}")
    
        # --- Step 1: Build the 2D profile wire ---
        # Wire: tl -> tr -> p_right -> arc(arc_mid) -> p_left -> tl
        # The arc from p_right(20,0) through (0,-20) to p_left(-20,0) curves downward.
        # This replaces the sharp apex with a smooth semicircular bottom.
        wire = (
            cq.Workplane("XY")
            .moveTo(tl[0], tl[1])
            .lineTo(tr[0], tr[1])
            .lineTo(p_right[0], p_right[1])
            .threePointArc(arc_mid, p_left)
            .lineTo(tl[0], tl[1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        bb1 = wire.val().BoundingBox()
        print(f"\n[Step 1 - Wire] BBox: x=[{bb1.xmin:.3f},{bb1.xmax:.3f}] xlen={bb1.xlen:.3f}")
        print(f"[Step 1 - Wire] BBox: y=[{bb1.ymin:.3f},{bb1.ymax:.3f}] ylen={bb1.ylen:.3f}")
        print(f"[Step 1 - Wire] Expected: xlen={s}, ymin={-r}, ymax={top_y:.4f}")
        print(f"[Step 1 - Wire] {'PASS xlen' if abs(bb1.xlen - s) < 0.1 else 'MISMATCH xlen'}")
        print(f"[Step 1 - Wire] {'PASS ymin' if abs(bb1.ymin - (-r)) < 0.1 else 'MISMATCH ymin'}")
        print(f"[Step 1 - Wire] {'PASS ymax' if abs(bb1.ymax - top_y) < 0.1 else 'MISMATCH ymax'}")
    
        # --- Step 2: Extrude the profile ---
        result = wire.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        actual_vol = result.val().Volume()
        print(f"\n[Step 2 - Extrude] BBox: x=[{bb2.xmin:.3f},{bb2.xmax:.3f}] xlen={bb2.xlen:.3f}")
        print(f"[Step 2 - Extrude] BBox: y=[{bb2.ymin:.3f},{bb2.ymax:.3f}] ylen={bb2.ylen:.3f}")
        print(f"[Step 2 - Extrude] BBox: z=[{bb2.zmin:.3f},{bb2.zmax:.3f}] zlen={bb2.zlen:.3f}")
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.4f} (expected {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] {'PASS vol' if abs(actual_vol - expected_vol)/expected_vol < 0.02 else 'MISMATCH vol'}")
    
        face_count  = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Faces: {face_count} (expected 6)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Extrude] Planar faces: {plane_faces} (expected 5)")
        print(f"[Step 2 - Extrude] {'PASS faces' if face_count == 6 else f'MISMATCH faces: {face_count}'}")
        print(f"[Step 2 - Extrude] {'PASS cyl' if cyl_faces == 1 else f'MISMATCH cyl: {cyl_faces}'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        bb_f = result.val().BoundingBox()
    
        # X extent = side length s
        assert abs(bb_f.xlen - s) < TOL, \
            f"X extent: expected {s}, got {bb_f.xlen:.4f}"
    
        # Z extent = depth
        assert abs(bb_f.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb_f.zlen:.4f}"
    
        # Y extent: from -r (bottom of arc) to top_y
        assert abs(bb_f.ymin - (-r)) < TOL, \
            f"Y min: expected {-r}, got {bb_f.ymin:.4f}"
        assert abs(bb_f.ymax - top_y) < TOL, \
            f"Y max: expected {top_y:.4f}, got {bb_f.ymax:.4f}"
    
        # Volume check (within 2%)
        actual_vol_f = result.val().Volume()
        assert abs(actual_vol_f - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol_f:.2f}"
    
        # Face count: 2 flat profile faces + 2 triangle side faces + 1 top edge face + 1 cylindrical = 6
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Cylindrical face (from semicircle arc)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Planar faces
        assert result.faces("%Plane").size() == 5, \
            f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
    
        # Symmetry: center of mass at x≈0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X: expected ~0, got {com.x:.4f}"
    
        # The original apex (0, apex_y) should be OUTSIDE the solid (replaced by arc)
        apex_test = cq.Vector(0, apex_y, depth / 2)
        assert not result.val().isInside(apex_test), \
            f"Original apex point should be outside solid (replaced by arc)"
    
        # The arc bottom (0, -r) is on the boundary; a point just inside (above) should be inside
        just_above_arc = cq.Vector(0, -r + 2.0, depth / 2)
        assert result.val().isInside(just_above_arc), \
            f"Point just above arc bottom should be inside solid"
    
        # A point well inside the upper trapezoid should be inside
        interior = cq.Vector(0, top_y * 0.5, depth / 2)
        assert result.val().isInside(interior), \
            f"Interior point in upper trapezoid should be inside solid"
    
        # A point below the arc (outside the solid) should be outside
        below_arc = cq.Vector(0, -r - 2.0, depth / 2)
        assert not result.val().isInside(below_arc), \
            f"Point below arc should be outside solid"
    
        print("\n[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998714/gpt_generated.stl')
