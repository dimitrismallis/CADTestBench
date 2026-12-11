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
        # Rectangle: length=40, width=20 (smaller side ~half of larger)
        rect_length = 40.0
        rect_width  = 20.0
        # Trapezoid: longer base=20 (matches rect_width), shorter base=10, horizontal extent=20
        trap_horiz  = 20.0   # horizontal width of trapezoid
        trap_long   = 20.0   # longer base (left side, = rect_width)
        trap_short  = 10.0   # shorter base (right side)
        # Extrusion depth
        depth       = 15.0
    
        # --- Step 1: Build the combined 2D profile as a closed wire ---
        # Profile vertices (in XY plane):
        #   Rectangle portion: (0,0) -> (40,0) -> (40,20) -> (0,20) -> (0,0)
        #   Trapezoid portion attached at x=40:
        #     (40,0) -> (60,0) -> (60,10) -> (40,20)
        #   Combined closed polygon (going around):
        #     (0,0) -> (40,0) -> (60,0) -> (60,10) -> (40,20) -> (0,20) -> (0,0)
        #
        # Note: (0,0)->(40,0)->(60,0) are collinear, so the bottom is ONE face.
        # Distinct edges: bottom (y=0, full width), right (x=60, short), slant, top-left (y=20), left (x=0)
        # That gives 5 distinct edges -> 5 side faces + 2 end caps = 7 faces total.
    
        pts = [
            (0,   0),
            (40,  0),
            (60,  0),
            (60,  10),
            (40,  20),
            (0,   20),
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - Profile] BoundingBox: x={bb_wire.xlen:.2f}, y={bb_wire.ylen:.2f}, z={bb_wire.zlen:.2f}")
        print(f"[Step 1 - Profile] Expected: xlen=60, ylen=20, zlen=0")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb_wire.xlen - 60) < 0.1 and abs(bb_wire.ylen - 20) < 0.1 else 'MISMATCH: wire bounding box wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen=60, ylen=20, zlen=15")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - 60) < 0.1 and abs(bb.ylen - 20) < 0.1 and abs(bb.zlen - 15) < 0.1 else 'MISMATCH: extrude bounding box wrong'}")
    
        vol = result.val().Volume()
        # Area of profile = rect area + trapezoid area
        # rect: 40 * 20 = 800
        # trapezoid: 0.5 * (20 + 10) * 20 = 300
        rect_area = rect_length * rect_width
        trap_area  = 0.5 * (trap_long + trap_short) * trap_horiz
        profile_area = rect_area + trap_area
        expected_vol = profile_area * depth
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Profile area: rect={rect_area:.1f} + trap={trap_area:.1f} = {profile_area:.1f}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # (0,0)->(40,0)->(60,0) are collinear -> merged into 1 bottom face
        # Distinct perimeter edges: bottom(full), right(short), slant, top(rect portion), left
        # = 5 side faces + 2 end caps = 7 total
        print(f"[Step 2 - Extrude] Expected faces: 7 (5 sides + 2 caps, bottom edge merged due to collinearity)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 7 else 'MISMATCH: face count wrong'}")
    
        # Check all faces are planar
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected 7 all planar)")
        print(f"[Step 2 - Extrude] {'PASS' if planar_faces == 7 else 'MISMATCH: planar face count wrong'}")
    
        print(f"[Step 2 - Extrude] Solid center: {result.val().Center()}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 60) < TOL, f"X extent: expected 60, got {bb.xlen:.3f}"
        assert abs(bb.ylen - 20) < TOL, f"Y extent: expected 20, got {bb.ylen:.3f}"
        assert abs(bb.zlen - 15) < TOL, f"Z extent: expected 15, got {bb.zlen:.3f}"
    
        # Bounding box min/max
        assert abs(bb.xmin - 0) < TOL, f"xmin: expected 0, got {bb.xmin:.3f}"
        assert abs(bb.xmax - 60) < TOL, f"xmax: expected 60, got {bb.xmax:.3f}"
        assert abs(bb.ymin - 0) < TOL, f"ymin: expected 0, got {bb.ymin:.3f}"
        assert abs(bb.ymax - 20) < TOL, f"ymax: expected 20, got {bb.ymax:.3f}"
        assert abs(bb.zmin - 0) < TOL, f"zmin: expected 0, got {bb.zmin:.3f}"
        assert abs(bb.zmax - 15) < TOL, f"zmax: expected 15, got {bb.zmax:.3f}"
    
        # Volume: (rect_area + trap_area) * depth = (800 + 300) * 15 = 16500
        rect_area = rect_length * rect_width
        trap_area  = 0.5 * (trap_long + trap_short) * trap_horiz
        expected_vol = (rect_area + trap_area) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.1f}, got {actual_vol:.1f}"
    
        # Face count: 7 (5 side faces + 2 end caps)
        # The bottom edge is collinear across rectangle+trapezoid -> merged into 1 face
        assert result.faces().size() == 7, \
            f"Face count: expected 7, got {result.faces().size()}"
    
        # All faces should be planar (no curves in this shape)
        assert result.faces("%Plane").size() == 7, \
            f"Planar faces: expected 7, got {result.faces('%Plane').size()}"
    
        # Tiered check: point inside rectangle region should be inside solid
        solid = result.val()
        assert solid.isInside((20, 10, 7.5)), \
            "Point (20,10,7.5) in rectangle region should be inside solid"
    
        # Point inside trapezoid region should be inside solid
        # At x=50, y=5 is well within the trapezoid (top boundary ~15 at x=50)
        assert solid.isInside((50, 5, 7.5)), \
            "Point (50,5,7.5) in trapezoid region should be inside solid"
    
        # Point above the trapezoid step should be OUTSIDE solid
        # At x=50 (midpoint of trapezoid), top boundary y = 20 - (50-40)/20*(20-10) = 15
        # y=16 is safely above the slanted top face of the trapezoid
        assert not solid.isInside((50, 16, 7.5)), \
            "Point (50,16,7.5) above trapezoid step should be outside solid"
    
        # Point outside the solid entirely
        assert not solid.isInside((70, 10, 7.5)), \
            "Point (70,10,7.5) beyond x=60 should be outside solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00675498/gpt_generated.stl')
