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
        # Parameters
        rect_x = 0.5          # rectangle length along X
        rect_y = 0.433013     # rectangle length along Y
        slab_h = 0.125        # extrusion height of octagonal slab
        hex_diam = 0.5        # hexagon diameter (vertex-to-vertex)
        hex_r = hex_diam / 2  # circumradius = 0.25
        leg_len = 0.75        # hexagonal leg extrusion length
    
        # Triangle cut size: use a modest t for corner cuts
        # t = min(rect_x, rect_y) * 0.15 gives a clean octagon look
        t = min(rect_x, rect_y) * 0.15
        print(f"[Params] rect={rect_x} x {rect_y}, slab_h={slab_h}, hex_r={hex_r}, t={t:.6f}")
    
        hx = rect_x / 2  # 0.25
        hy = rect_y / 2  # 0.2165065
    
        # --- Step 1: Create octagonal profile ---
        # Octagon vertices (counter-clockwise from top-left)
        oct_pts = [
            (-hx + t,  hy),       # 0: top edge left
            ( hx - t,  hy),       # 1: top edge right
            ( hx,      hy - t),   # 2: right edge top
            ( hx,     -hy + t),   # 3: right edge bottom
            ( hx - t, -hy),       # 4: bottom edge right
            (-hx + t, -hy),       # 5: bottom edge left
            (-hx,     -hy + t),   # 6: left edge bottom
            (-hx,      hy - t),   # 7: left edge top
        ]
        print(f"[Step 1] Octagon vertices: {[(f'{p[0]:.4f}', f'{p[1]:.4f}') for p in oct_pts]}")
    
        # Build octagonal profile as a closed wire
        oct_profile = (
            cq.Workplane("XY")
            .moveTo(oct_pts[0][0], oct_pts[0][1])
            .lineTo(oct_pts[1][0], oct_pts[1][1])
            .lineTo(oct_pts[2][0], oct_pts[2][1])
            .lineTo(oct_pts[3][0], oct_pts[3][1])
            .lineTo(oct_pts[4][0], oct_pts[4][1])
            .lineTo(oct_pts[5][0], oct_pts[5][1])
            .lineTo(oct_pts[6][0], oct_pts[6][1])
            .lineTo(oct_pts[7][0], oct_pts[7][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = oct_profile.vals()[0]
        print(f"[Step 1 - Octagon wire] Wire type: {type(wire)}")
        print(f"[Step 1 - Octagon wire] Number of edges in wire: {len(wire.Edges())}")
        print(f"[Step 1 - Octagon wire] Expected: 8 edges")
        print(f"[Step 1 - Octagon wire] {'PASS' if len(wire.Edges()) == 8 else 'MISMATCH: edge count wrong'}")
    
        # --- Step 2: Extrude octagonal profile to create slab ---
        slab = oct_profile.extrude(slab_h)
    
        # --- Debug: Step 2 ---
        bb = slab.val().BoundingBox()
        vol = slab.val().Volume()
        oct_area = rect_x * rect_y - 4 * 0.5 * t * t
        expected_vol = oct_area * slab_h
        print(f"[Step 2 - Slab] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Slab] Expected bbox: x={rect_x}, y={rect_y:.6f}, z={slab_h}")
        print(f"[Step 2 - Slab] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Slab] Faces: {slab.faces().size()} (expected: 10 for octagonal prism)")
        print(f"[Step 2 - Slab] {'PASS' if abs(bb.xlen - rect_x) < 0.001 and abs(bb.ylen - rect_y) < 0.001 and abs(bb.zlen - slab_h) < 0.001 else 'MISMATCH: bbox wrong'}")
    
        # --- Step 3: Add hexagonal legs ---
        # Two hexagons centered at (±hx, 0) on the bottom face (z=0)
        # Hexagon diameter = 0.5, circumradius = 0.25
        # Hexagons are centered at the ends of the slab (x = ±0.25)
        # Each hexagon extends ±0.25 in X from its center, so total X span = 1.0
        # Extrude downward (combine=True fuses with slab)
        result = (
            slab
            .faces("<Z")
            .workplane()
            .pushPoints([(hx, 0), (-hx, 0)])
            .polygon(6, hex_diam)
            .extrude(leg_len, combine=True)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hex_area = (3 * math.sqrt(3) / 2) * hex_r**2
        expected_vol_total = oct_area * slab_h + 2 * hex_area * leg_len
        print(f"[Step 3 - With legs] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - With legs] Expected z extent: {slab_h + leg_len:.6f}")
        # X extent: hexagons centered at ±0.25 with radius 0.25 → total X = 1.0
        expected_x = 2 * hx + hex_diam  # = 0.5 + 0.5 = 1.0... wait
        # Actually: left hex center at -0.25, extends to -0.25-0.25=-0.5
        #           right hex center at +0.25, extends to +0.25+0.25=+0.5
        #           total X span = 1.0
        expected_x_span = 2 * (hx + hex_r)  # = 2*(0.25+0.25) = 1.0
        print(f"[Step 3 - With legs] Expected x extent: {expected_x_span:.6f}")
        print(f"[Step 3 - With legs] Volume: {vol:.6f}")
        print(f"[Step 3 - With legs] Expected volume (approx): {expected_vol_total:.6f}")
        print(f"[Step 3 - With legs] Faces: {result.faces().size()}")
        z_ok = abs(bb.zlen - (slab_h + leg_len)) < 0.01
        x_ok = abs(bb.xlen - expected_x_span) < 0.01
        print(f"[Step 3 - With legs] Z {'PASS' if z_ok else 'MISMATCH'}, X {'PASS' if x_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        final_bb = result.val().BoundingBox()
    
        # Z extent: slab (0.125) + legs (0.75) = 0.875
        assert abs(final_bb.zlen - (slab_h + leg_len)) < TOL, \
            f"Z extent: expected {slab_h + leg_len:.4f}, got {final_bb.zlen:.4f}"
    
        # X extent: hexagons centered at ±0.25 with circumradius 0.25 → total = 1.0
        expected_x_total = 2 * (hx + hex_r)  # 1.0
        assert abs(final_bb.xlen - expected_x_total) < TOL, \
            f"X extent: expected {expected_x_total:.4f}, got {final_bb.xlen:.4f}"
    
        # Y extent: hexagon diameter = 0.5 (the hex is wider than the slab in Y)
        # hex_r = 0.25, so hex spans ±0.25 in Y → ylen = 0.5
        # But slab is 0.433013 in Y, which is larger than 0.5
        # So Y extent should be max(rect_y, hex_diam) = 0.433013
        expected_y = rect_y  # slab is wider in Y than hexagon
        assert abs(final_bb.ylen - expected_y) < TOL, \
            f"Y extent: expected {expected_y:.4f}, got {final_bb.ylen:.4f}"
    
        # Volume: slab + 2 hexagonal prisms (minus overlap at slab bottom)
        final_vol = result.val().Volume()
        assert final_vol > oct_area * slab_h, \
            f"Volume should exceed slab alone ({oct_area * slab_h:.4f}), got {final_vol:.4f}"
        # Upper bound: slab + 2 full hex prisms (no overlap subtraction)
        upper_vol = oct_area * slab_h + 2 * hex_area * leg_len + 0.05
        assert final_vol < upper_vol, \
            f"Volume too large: expected < {upper_vol:.4f}, got {final_vol:.4f}"
    
        # Face count
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 10, f"Expected at least 10 faces, got {face_count}"
    
        # Solid count
        solids_count = result.solids().size()
        print(f"[Final] Solids count: {solids_count}")
        assert solids_count >= 1, f"Expected at least 1 solid, got {solids_count}"
    
        # Planar faces
        planar_faces = result.faces("%Plane").size()
        print(f"[Final] Planar faces: {planar_faces}")
        assert planar_faces >= 10, f"Expected at least 10 planar faces, got {planar_faces}"
    
        # Check Z range: bottom of legs at -leg_len, top of slab at slab_h
        print(f"[Final] Z range: {final_bb.zmin:.4f} to {final_bb.zmax:.4f}")
        assert abs(final_bb.zmax - slab_h) < TOL, \
            f"Z max: expected {slab_h:.4f}, got {final_bb.zmax:.4f}"
        assert abs(final_bb.zmin - (-leg_len)) < TOL, \
            f"Z min: expected {-leg_len:.4f}, got {final_bb.zmin:.4f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998698/gpt_generated.stl')
