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
        outer_radius = 20.0
        height = 15.0
        inner_radius = 10.0   # ~half of outer radius
        channel_size = 6.0    # square channel side length
    
        # --- Step 1: Create base cylinder ---
        # Draw a circle on XY plane and extrude upward
        result = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        expected_vol = math.pi * outer_radius**2 * height
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected bbox: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {actual_vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base Cylinder] Face count: {result.faces().size()} (expected: 3 for cylinder: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.1 and abs(bb.zlen - height) < 0.1 else 'MISMATCH: bbox wrong'}")
        print(f"[Step 1 - Base Cylinder] Volume {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Cut center hole (inner circle, radius ~half of outer) ---
        result = result.faces(">Z").workplane().circle(inner_radius).cutThruAll()
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        hole_vol = math.pi * inner_radius**2 * height
        expected_vol_after_hole = math.pi * outer_radius**2 * height - hole_vol
        actual_vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Center Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Center Hole] Volume: {actual_vol:.2f}, Expected: {expected_vol_after_hole:.2f}")
        print(f"[Step 2 - Center Hole] Cylindrical faces: {cyl_faces} (expected: 2 — outer and inner)")
        print(f"[Step 2 - Center Hole] Planar faces: {result.faces('%Plane').size()} (expected: 2 — top and bottom annular rings)")
        print(f"[Step 2 - Center Hole] Volume {'PASS' if abs(actual_vol - expected_vol_after_hole) / expected_vol_after_hole < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Cut channel along height ---
        # A small square (channel_size x channel_size) centered at the outer edge (x=outer_radius, y=0)
        # This cuts into the cylinder wall from the outside, creating a channel along the full height.
        # The square spans x=(outer_radius - channel_size/2) to x=(outer_radius + channel_size/2)
        # and y=(-channel_size/2) to y=(channel_size/2).
        # Only the part overlapping the cylinder is actually cut.
        result = (
            result.faces(">Z").workplane()
            .center(outer_radius, 0)
            .rect(channel_size, channel_size)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        actual_vol = result.val().Volume()
    
        # After the channel cut, the solid's xmax is determined by the cylinder's circular boundary
        # at y = ±channel_size/2. At those y-values, the cylinder edge is at:
        # x = sqrt(outer_radius^2 - (channel_size/2)^2)
        x_at_channel_wall = math.sqrt(outer_radius**2 - (channel_size / 2)**2)
        expected_xlen = outer_radius + x_at_channel_wall  # xmin=-outer_radius, xmax=x_at_channel_wall
        expected_ylen = 2 * outer_radius  # unchanged
        expected_zlen = height
    
        print(f"[Step 3 - Channel] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Channel] Expected bbox: x≈{expected_xlen:.2f}, y={expected_ylen:.2f}, z={expected_zlen:.2f}")
        print(f"[Step 3 - Channel] Volume: {actual_vol:.2f}")
        print(f"[Step 3 - Channel] Volume should be less than step2 volume ({expected_vol_after_hole:.2f})")
        print(f"[Step 3 - Channel] Face count: {result.faces().size()}")
        print(f"[Step 3 - Channel] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 3 - Channel] Planar faces: {result.faces('%Plane').size()}")
        print(f"[Step 3 - Channel] xlen {'PASS' if abs(bb.xlen - expected_xlen) < 0.5 else 'MISMATCH'}")
        print(f"[Step 3 - Channel] Volume reduced {'PASS' if actual_vol < expected_vol_after_hole else 'MISMATCH'}")
    
        # Point containment checks
        solid_shape = result.val()
    
        # Point at outer edge along channel axis (x=outer_radius, y=0) — should NOT be inside solid (channel cut)
        channel_center_point = (outer_radius, 0, height / 2)
        point_in_channel = solid_shape.isInside(channel_center_point)
        print(f"[Step 3 - Channel] Point at outer edge {channel_center_point} inside solid: {point_in_channel} (expected: False — channel cut)")
    
        # Point in the solid wall (away from channel) — should be inside solid
        wall_point = (0, outer_radius * 0.75, height / 2)
        point_in_wall = solid_shape.isInside(wall_point)
        print(f"[Step 3 - Channel] Point in wall {wall_point} inside solid: {point_in_wall} (expected: True)")
    
        # Center of cylinder (in hole) — should NOT be inside solid
        center_point = (0, 0, height / 2)
        point_in_center = solid_shape.isInside(center_point)
        print(f"[Step 3 - Channel] Point at center {center_point} inside solid: {point_in_center} (expected: False — hole)")
    
        # --- Final object verification ---
        TOL = 0.5  # slightly relaxed for curved geometry bounding box
        bb = result.val().BoundingBox()
    
        # After channel cut, xmax of solid = sqrt(R^2 - (channel_size/2)^2) because the
        # channel removes the rightmost part of the cylinder. xmin = -outer_radius.
        x_at_channel_wall = math.sqrt(outer_radius**2 - (channel_size / 2)**2)
        expected_xlen = outer_radius + x_at_channel_wall
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"BBox xlen: expected {expected_xlen:.2f}, got {bb.xlen:.2f}"
    
        # Y bounding box: symmetric, channel is along X axis so Y is still ±outer_radius
        assert abs(bb.ylen - 2 * outer_radius) < TOL, \
            f"BBox ylen: expected {2*outer_radius:.2f}, got {bb.ylen:.2f}"
    
        # Z bounding box: should be the cylinder height
        assert abs(bb.zlen - height) < TOL, \
            f"BBox zlen: expected {height:.2f}, got {bb.zlen:.2f}"
    
        # Volume: should be less than the annular cylinder (hole + channel removed)
        annular_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        assert result.val().Volume() < annular_vol, \
            f"Volume should be less than annular cylinder {annular_vol:.2f}, got {result.val().Volume():.2f}"
        assert result.val().Volume() > 0, \
            f"Volume must be positive, got {result.val().Volume():.2f}"
    
        # Cylindrical faces: at least 2 (outer cylinder surface + inner hole surface)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, \
            f"Expected at least 2 cylindrical faces, got {cyl_face_count}"
    
        # Planar faces: top and bottom (each may be split by channel) + channel walls
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count >= 4, \
            f"Expected at least 4 planar faces (top, bottom, channel walls), got {planar_face_count}"
    
        # Point containment checks
        solid_shape = result.val()
    
        # Center of cylinder (in hole) — should NOT be inside solid
        assert not solid_shape.isInside((0, 0, height / 2)), \
            "Center point should be inside the hole (not in solid)"
    
        # Point in the solid wall — should be inside solid
        assert solid_shape.isInside((0, outer_radius * 0.75, height / 2)), \
            "Point in cylinder wall should be inside solid"
    
        # Point at outer edge along channel axis — should NOT be inside solid (channel cut)
        assert not solid_shape.isInside((outer_radius, 0, height / 2)), \
            "Point at outer edge along channel should be cut (not in solid)"
    
        # Point deep inside the channel cut region — should NOT be inside solid
        assert not solid_shape.isInside((outer_radius - 1.0, 0, height / 2)), \
            "Point inside channel region should be cut (not in solid)"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672309/gpt_generated.stl')
