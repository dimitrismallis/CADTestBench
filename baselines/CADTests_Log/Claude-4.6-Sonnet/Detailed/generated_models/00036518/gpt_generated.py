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
        diameter = 0.375
        radius = diameter / 2.0       # 0.1875
        height = 0.691189
        top_length = 0.208765         # remaining width along top after cut
    
        # --- Step 1: Create the base cylinder ---
        # Cylinder centered at origin, axis along Z
        cyl = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        bb = cyl.val().BoundingBox()
        vol_cyl = math.pi * radius**2 * height
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Cylinder] Volume: {cyl.val().Volume():.6f} (expected: {vol_cyl:.6f})")
        print(f"[Step 1 - Cylinder] Faces: {cyl.faces().size()} (expected: 3)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - diameter) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Define cut plane geometry ---
        # Cylinder centered at origin:
        #   base at z = -height/2, top at z = +height/2
        # Cut plane:
        #   At base (z=z_base): passes through x = +radius (right edge of cylinder)
        #   At top  (z=z_top):  passes through x = radius - top_length
        # The cut removes the region to the RIGHT of this plane (smaller portion)
    
        z_base = -height / 2.0   # -0.345595
        z_top  = +height / 2.0   # +0.345595
    
        x_at_base = radius                  # +0.1875
        x_at_top  = radius - top_length     # 0.1875 - 0.208765 = -0.021265
    
        print(f"[Step 2 - Cut geometry] z_base={z_base:.6f}, z_top={z_top:.6f}")
        print(f"[Step 2 - Cut geometry] x_at_base={x_at_base:.6f}, x_at_top={x_at_top:.6f}")
    
        # Volume of the cut segment (approximate using integration or geometry)
        # The cut plane tilts from x=0.1875 at bottom to x=-0.021265 at top
        # This removes a slanted wedge from the right side
        fraction_removed_base = 0.0  # at base, cut is at the very edge (removes nothing at base)
        # At top, cut is at x=-0.021265, which is left of center
        # Fraction of circle area to the right of x=-0.021265:
        # Using circular segment formula: A = r^2 * arccos(d/r) - d*sqrt(r^2-d^2)
        # where d = x_at_top = -0.021265 (distance from center)
        d_top = x_at_top  # -0.021265
        area_circle = math.pi * radius**2
        # Area to the right of x=d_top in a circle of radius r:
        # = r^2 * arccos(d/r) - d*sqrt(r^2-d^2)
        area_right_top = radius**2 * math.acos(d_top/radius) - d_top * math.sqrt(radius**2 - d_top**2)
        print(f"[Step 2 - Cut geometry] Area of circle to right of cut at top: {area_right_top:.6f}")
        print(f"[Step 2 - Cut geometry] Fraction of circle area: {area_right_top/area_circle:.4f}")
    
        # --- Step 3: Create the cutting solid as a prism ---
        # The cutting solid is defined by a polygon in the XZ plane, extruded in Y.
        # Polygon vertices (in XZ plane, large_x ensures full coverage):
        large_x = radius + 1.0   # well beyond cylinder boundary
        large_y = radius + 1.0   # extend in Y to cover full cylinder
    
        # The cutting prism cross-section in XZ plane:
        # Going clockwise:
        # (x_at_base, z_base) -> (large_x, z_base) -> (large_x, z_top) -> (x_at_top, z_top)
        # This is a trapezoid that covers the region to be removed
    
        # Build the cutting solid using a face + extrude approach
        # Create the profile as a closed wire in the XZ plane
        # Points in XZ (will be mapped to XY for the workplane, then extruded in Z)
    
        # Use the YZ workplane (normal = X), draw in YZ, extrude in X direction
        # Actually, let's use a direct approach: create vertices and make a solid
    
        # Create cutting solid using Workplane on XZ plane
        # Draw the trapezoidal profile in XZ, extrude in Y direction
    
        # Points of the trapezoid in XZ plane (x, z coordinates):
        pts_xz = [
            (x_at_base, z_base),
            (large_x,   z_base),
            (large_x,   z_top),
            (x_at_top,  z_top),
        ]
    
        print(f"[Step 3 - Cutter] Trapezoid vertices (XZ): {pts_xz}")
    
        # Build the cutter: draw profile on XZ plane, extrude in Y
        # CadQuery XZ plane: x=X, y=Z (the "up" direction in XZ plane is Z)
        # We draw the 2D profile in the XZ plane (using x,z as the 2D coords)
        # then extrude in the Y direction (normal to XZ plane)
    
        cutter = (
            cq.Workplane("XZ")
            .moveTo(pts_xz[0][0], pts_xz[0][1])
            .lineTo(pts_xz[1][0], pts_xz[1][1])
            .lineTo(pts_xz[2][0], pts_xz[2][1])
            .lineTo(pts_xz[3][0], pts_xz[3][1])
            .close()
            .extrude(large_y * 2, both=True)
        )
    
        # --- Debug: Step 3 ---
        bb_c = cutter.val().BoundingBox()
        print(f"[Step 3 - Cutter] BoundingBox: x=[{bb_c.xmin:.4f},{bb_c.xmax:.4f}], y=[{bb_c.ymin:.4f},{bb_c.ymax:.4f}], z=[{bb_c.zmin:.4f},{bb_c.zmax:.4f}]")
        print(f"[Step 3 - Cutter] x covers right side of cylinder: {'PASS' if bb_c.xmin <= x_at_base and bb_c.xmax > radius else 'MISMATCH'}")
        print(f"[Step 3 - Cutter] z covers full height: {'PASS' if bb_c.zmin <= z_base and bb_c.zmax >= z_top else 'MISMATCH'}")
        print(f"[Step 3 - Cutter] y covers full cylinder: {'PASS' if bb_c.ymin <= -radius and bb_c.ymax >= radius else 'MISMATCH'}")
    
        # --- Step 4: Perform the boolean cut ---
        result = cyl.cut(cutter)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol_result = result.val().Volume()
        print(f"[Step 4 - After cut] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 4 - After cut] Volume: {vol_result:.6f}")
        print(f"[Step 4 - After cut] Original cylinder volume: {vol_cyl:.6f}")
        print(f"[Step 4 - After cut] Volume fraction remaining: {vol_result/vol_cyl:.4f} (expected ~0.667)")
        print(f"[Step 4 - After cut] Faces: {result.faces().size()}")
        cyl_faces_4 = result.faces("%Cylinder").size()
        plane_faces_4 = result.faces("%Plane").size()
        print(f"[Step 4 - After cut] Cylindrical faces: {cyl_faces_4}, Planar faces: {plane_faces_4}")
        print(f"[Step 4 - After cut] {'PASS' if 0.50 < vol_result/vol_cyl < 0.85 else 'MISMATCH: volume fraction unexpected'}")
    
        # --- Step 5: Rotate for proper orientation ---
        # Rotate 90 degrees around X axis so the cylinder axis is horizontal (along Y)
        result_oriented = result.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # --- Debug: Step 5 ---
        bb5 = result_oriented.val().BoundingBox()
        print(f"[Step 5 - After rotation] BoundingBox: x={bb5.xlen:.4f}, y={bb5.ylen:.4f}, z={bb5.zlen:.4f}")
        print(f"[Step 5 - After rotation] Volume: {result_oriented.val().Volume():.6f}")
        print(f"[Step 5 - After rotation] Faces: {result_oriented.faces().size()}")
    
        # Center the object at origin
        center = result_oriented.val().CenterOfBoundBox()
        print(f"[Step 5 - Center of bbox] ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
    
        result_final = result_oriented.translate((-center.x, -center.y, -center.z))
    
        bb_f = result_final.val().BoundingBox()
        print(f"[Step 5 - After centering] BBox: x=[{bb_f.xmin:.4f},{bb_f.xmax:.4f}], y=[{bb_f.ymin:.4f},{bb_f.ymax:.4f}], z=[{bb_f.zmin:.4f},{bb_f.zmax:.4f}]")
        print(f"[Step 5 - After centering] Volume: {result_final.val().Volume():.6f}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result_final.val().BoundingBox()
        vol_final = result_final.val().Volume()
    
        # After 90° rotation around X: cylinder axis goes from Z to Y
        # x extent ~ diameter, y extent ~ height, z extent ~ diameter
        assert abs(bb_final.xlen - diameter) < TOL, \
            f"X extent: expected ~{diameter:.4f}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - height) < TOL, \
            f"Y extent: expected ~{height:.4f}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - diameter) < TOL, \
            f"Z extent: expected ~{diameter:.4f}, got {bb_final.zlen:.4f}"
    
        # Volume check: should be between 50% and 85% of original cylinder
        assert 0.50 * vol_cyl < vol_final < 0.85 * vol_cyl, \
            f"Volume fraction: expected 50-85% of {vol_cyl:.6f}, got {vol_final:.6f} ({vol_final/vol_cyl:.3f})"
    
        # Face count: sliced cylinder should have >= 4 faces
        face_count = result_final.faces().size()
        assert face_count >= 4, f"Face count: expected >= 4, got {face_count}"
    
        # Should have cylindrical faces
        cyl_faces = result_final.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1, got {cyl_faces}"
    
        # Should have planar faces (cut face + end caps)
        planar_faces = result_final.faces("%Plane").size()
        assert planar_faces >= 2, f"Planar faces: expected >= 2, got {planar_faces}"
    
        # Object should be centered near origin (bounding box center)
        center_final = result_final.val().CenterOfBoundBox()
        assert abs(center_final.x) < TOL, f"Center X: expected ~0, got {center_final.x:.4f}"
        assert abs(center_final.y) < TOL, f"Center Y: expected ~0, got {center_final.y:.4f}"
        assert abs(center_final.z) < TOL, f"Center Z: expected ~0, got {center_final.z:.4f}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"[Final Verification] Volume: {vol_final:.6f} ({vol_final/vol_cyl*100:.1f}% of full cylinder)")
        print(f"[Final Verification] Faces: {face_count} (cylindrical: {cyl_faces}, planar: {planar_faces})")
        print(f"[Final Verification] BBox: {bb_final.xlen:.4f} x {bb_final.ylen:.4f} x {bb_final.zlen:.4f}")
    
        return result_final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00036518/gpt_generated.stl')
