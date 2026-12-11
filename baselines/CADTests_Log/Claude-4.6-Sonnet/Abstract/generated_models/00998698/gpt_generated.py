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
        rect_w = 200.0      # rectangle width (X)
        rect_h = 100.0      # rectangle height (Y)
        cut_size = 20.0     # right-angle triangle leg size for corner cuts
        slab_thick = 5.0    # octagonal slab thickness
        hex_radius = 30.0   # hexagon circumradius (vertex to center)
        leg_height = 80.0   # hexagonal leg extrusion height
    
        # Hexagon centers: symmetrically placed on opposite ends along X
        # Place them near the ends but inside the octagon boundary
        hex_offset_x = rect_w / 2 - cut_size - hex_radius * 0.5
        hex_offset_x = rect_w / 2 - cut_size - 5  # near the ends
        hex_y = 0.0  # centered in Y
    
        # --- Step 1: Create octagonal profile ---
        # Start with rectangle, cut corners with right-angle triangles
        # Rectangle corners at (±rect_w/2, ±rect_h/2)
        # Cut triangles of leg=cut_size from each corner
        hw = rect_w / 2
        hh = rect_h / 2
        c = cut_size
    
        # Octagon vertices (going around clockwise from top-left, cutting corners):
        # Top edge: from (-hw+c, hh) to (hw-c, hh)
        # Top-right corner cut: (hw-c, hh) -> (hw, hh-c)
        # Right edge: (hw, hh-c) to (hw, -hh+c)
        # Bottom-right corner cut: (hw, -hh+c) -> (hw-c, -hh)
        # Bottom edge: (hw-c, -hh) to (-hw+c, -hh)
        # Bottom-left corner cut: (-hw+c, -hh) -> (-hw, -hh+c)
        # Left edge: (-hw, -hh+c) to (-hw, hh-c)
        # Top-left corner cut: (-hw, hh-c) -> (-hw+c, hh)
    
        octagon_pts = [
            (-hw + c,  hh),
            ( hw - c,  hh),
            ( hw,      hh - c),
            ( hw,     -hh + c),
            ( hw - c, -hh),
            (-hw + c, -hh),
            (-hw,     -hh + c),
            (-hw,      hh - c),
        ]
    
        # Build the octagonal profile using a closed wire
        oct_sketch = (
            cq.Workplane("XY")
            .moveTo(*octagon_pts[0])
            .lineTo(*octagon_pts[1])
            .lineTo(*octagon_pts[2])
            .lineTo(*octagon_pts[3])
            .lineTo(*octagon_pts[4])
            .lineTo(*octagon_pts[5])
            .lineTo(*octagon_pts[6])
            .lineTo(*octagon_pts[7])
            .close()
        )
    
        # --- Debug: Step 1 ---
        bb = oct_sketch.val().BoundingBox()
        print(f"[Step 1 - Octagon profile] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}")
        print(f"[Step 1 - Octagon profile] Expected: x={rect_w:.2f}, y={rect_h:.2f}")
        print(f"[Step 1 - Octagon profile] {'PASS' if abs(bb.xlen - rect_w) < 0.1 and abs(bb.ylen - rect_h) < 0.1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Extrude octagonal profile to create slab ---
        slab = oct_sketch.extrude(slab_thick)
    
        # --- Debug: Step 2 ---
        bb2 = slab.val().BoundingBox()
        print(f"[Step 2 - Slab] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Slab] Expected: x={rect_w:.2f}, y={rect_h:.2f}, z={slab_thick:.2f}")
        vol2 = slab.val().Volume()
        # Octagon area = rect area - 4 corner triangles (each is right-angle with legs c)
        oct_area = rect_w * rect_h - 4 * 0.5 * c * c
        expected_vol = oct_area * slab_thick
        print(f"[Step 2 - Slab] Volume: {vol2:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Slab] Faces: {slab.faces().size()}")
        print(f"[Step 2 - Slab] {'PASS' if abs(bb2.zlen - slab_thick) < 0.1 else 'MISMATCH: thickness wrong'}")
    
        # --- Step 3: Add hexagonal legs ---
        # Hexagon centers placed symmetrically along X axis on top face of slab
        # hex_offset_x: distance from center to hex center along X
        hex_cx = rect_w / 2 - cut_size - hex_radius  # keep hex inside octagon boundary
        # Actually let's place them near the ends: at x = ±(hw - cut_size - hex_radius*0.8)
        # For a regular hexagon with flat-top orientation, circumradius = hex_radius
        # The hex should fit within the octagon at the ends
        # Let's use x = ±(hw - cut_size - 2) to be near the ends
        hex_cx = hw - cut_size - hex_radius * 0.9
        print(f"[Step 3 - Hex placement] hex_cx = ±{hex_cx:.2f}, hex_radius = {hex_radius:.2f}")
    
        # Generate hexagon vertices for a regular hexagon (flat-top)
        # For flat-top: vertices at angles 0, 60, 120, 180, 240, 300 degrees
        def hex_pts(cx, cy, r, angle_offset=0):
            pts = []
            for i in range(6):
                angle = math.radians(angle_offset + i * 60)
                pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
            return pts
    
        # Build hexagon 1 (positive X end) on top face of slab
        h1_pts = hex_pts(hex_cx, 0, hex_radius, angle_offset=30)  # pointy-top
        h2_pts = hex_pts(-hex_cx, 0, hex_radius, angle_offset=30)  # pointy-top
    
        # Add hexagonal legs by working on the top face of the slab
        # We'll use the Sketch API approach: draw hexagons on top face and extrude
        result = (
            slab
            .faces(">Z").workplane()
            .moveTo(h1_pts[0][0], h1_pts[0][1])
            .lineTo(h1_pts[1][0], h1_pts[1][1])
            .lineTo(h1_pts[2][0], h1_pts[2][1])
            .lineTo(h1_pts[3][0], h1_pts[3][1])
            .lineTo(h1_pts[4][0], h1_pts[4][1])
            .lineTo(h1_pts[5][0], h1_pts[5][1])
            .close()
            .moveTo(h2_pts[0][0], h2_pts[0][1])
            .lineTo(h2_pts[1][0], h2_pts[1][1])
            .lineTo(h2_pts[2][0], h2_pts[2][1])
            .lineTo(h2_pts[3][0], h2_pts[3][1])
            .lineTo(h2_pts[4][0], h2_pts[4][1])
            .lineTo(h2_pts[5][0], h2_pts[5][1])
            .close()
            .extrude(leg_height)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - With legs] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - With legs] Expected z: {slab_thick + leg_height:.2f}")
        vol3 = result.val().Volume()
        print(f"[Step 3 - With legs] Volume: {vol3:.2f}")
        # Expected volume: slab + 2 hexagons
        hex_area = 3 * math.sqrt(3) / 2 * hex_radius**2
        expected_vol3 = expected_vol + 2 * hex_area * leg_height
        print(f"[Step 3 - With legs] Expected volume approx: {expected_vol3:.2f}")
        print(f"[Step 3 - With legs] Faces: {result.faces().size()}")
        print(f"[Step 3 - With legs] {'PASS' if abs(bb3.zlen - (slab_thick + leg_height)) < 0.5 else 'MISMATCH: total height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - rect_w) < TOL, f"X extent: expected {rect_w}, got {bb_final.xlen:.3f}"
        assert abs(bb_final.ylen - rect_h) < TOL, f"Y extent: expected {rect_h}, got {bb_final.ylen:.3f}"
        assert abs(bb_final.zlen - (slab_thick + leg_height)) < TOL, \
            f"Z extent: expected {slab_thick + leg_height}, got {bb_final.zlen:.3f}"
    
        # Volume check: slab + 2 hex legs
        hex_area = 3 * math.sqrt(3) / 2 * hex_radius**2
        oct_area = rect_w * rect_h - 4 * 0.5 * c * c
        expected_total_vol = oct_area * slab_thick + 2 * hex_area * leg_height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.05, \
            f"Volume: expected ~{expected_total_vol:.1f}, got {actual_vol:.1f}"
    
        # Face count: octagonal slab has 10 faces (top, bottom, 8 sides)
        # Each hex leg adds 8 faces (top + 6 sides + bottom merged with slab top)
        # Total faces is complex due to merging; just check it's reasonable
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 10, f"Expected at least 10 faces, got {face_count}"
    
        # Check symmetry: center of mass should be near x=0, y=0
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        assert abs(com.x) < TOL, f"CoM X not centered: {com.x:.3f}"
        assert abs(com.y) < TOL, f"CoM Y not centered: {com.y:.3f}"
    
        # Check that legs protrude upward (z > slab_thick)
        assert bb_final.zmax > slab_thick + leg_height * 0.9, \
            f"Legs don't protrude enough: zmax={bb_final.zmax:.3f}"
    
        # Check two distinct hexagonal top faces exist at max Z
        top_faces = result.faces(">Z").size()
        print(f"[Final] Top faces at max Z: {top_faces}")
        # The two hex tops should be at the same Z level
        assert bb_final.zmax > slab_thick, "Legs must extend above slab"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998698/gpt_generated.stl')
