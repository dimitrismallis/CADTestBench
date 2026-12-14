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
        total_height = 100.0   # height of vertical arm
        total_width  = 60.0    # width of horizontal arm
        thickness    = 10.0    # wall thickness for both arms
        depth        = 20.0    # extrusion depth (into Z)
    
        # --- Step 1: Draw the L-shaped 2D profile on XY plane ---
        # Vertices of the L (counter-clockwise from bottom-left):
        # (0,0) -> (total_width, 0) -> (total_width, thickness) ->
        # (thickness, thickness) -> (thickness, total_height) -> (0, total_height) -> close
        l_profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(total_width, 0)
            .lineTo(total_width, thickness)
            .lineTo(thickness, thickness)
            .lineTo(thickness, total_height)
            .lineTo(0, total_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = l_profile.vals()[0]
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - L-profile wire] BoundingBox: x={bb_wire.xlen:.2f}, y={bb_wire.ylen:.2f}, z={bb_wire.zlen:.2f}")
        print(f"[Step 1 - L-profile wire] Expected: x={total_width:.2f}, y={total_height:.2f}, z=0.00")
        print(f"[Step 1 - L-profile wire] {'PASS' if abs(bb_wire.xlen - total_width) < 0.01 and abs(bb_wire.ylen - total_height) < 0.01 else 'MISMATCH: wire dimensions wrong'}")
    
        # --- Step 2: Extrude the L-profile to create the 3D bracket ---
        result = l_profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={total_width:.2f}, y={total_height:.2f}, z={depth:.2f}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - total_width) < 0.01 and abs(bb.ylen - total_height) < 0.01 and abs(bb.zlen - depth) < 0.01 else 'MISMATCH: extrude dimensions wrong'}")
    
        # Volume of L-shape = (full rect - missing corner)
        # Full rect = total_width * total_height
        # Missing corner = (total_width - thickness) * (total_height - thickness)
        l_area = total_width * total_height - (total_width - thickness) * (total_height - thickness)
        expected_vol = l_area * depth
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Face counts ---
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Total faces: {total_faces} (expected: 8 for L-shape extrusion)")
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 8 — all faces are planar)")
        print(f"[Step 2 - Extrude] Face count {'PASS' if total_faces == 8 else 'MISMATCH: expected 8 faces'}")
    
        # --- Debug: Step 2 - Edge counts ---
        total_edges = result.edges().size()
        print(f"[Step 2 - Extrude] Total edges: {total_edges} (expected: 18 for L-shape extrusion)")
        print(f"[Step 2 - Extrude] Edge count {'PASS' if total_edges == 18 else 'MISMATCH: expected 18 edges'}")
    
        # --- Debug: Step 2 - Vertex counts ---
        total_verts = result.vertices().size()
        print(f"[Step 2 - Extrude] Total vertices: {total_verts} (expected: 12 for L-shape extrusion)")
        print(f"[Step 2 - Extrude] Vertex count {'PASS' if total_verts == 12 else 'MISMATCH: expected 12 vertices'}")
    
        # --- Debug: Step 2 - Bounding box position ---
        print(f"[Step 2 - Extrude] BBox xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] BBox ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] BBox zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
    
        # --- Debug: Step 2 - Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
        print(f"[Step 2 - Extrude] Expected Z center: {depth/2:.2f}")
        print(f"[Step 2 - Extrude] Z center {'PASS' if abs(com.z - depth/2) < 0.1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - total_width) < TOL, \
            f"X extent: expected {total_width}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - total_height) < TOL, \
            f"Y extent: expected {total_height}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - depth) < TOL, \
            f"Z extent (depth): expected {depth}, got {bb_final.zlen:.4f}"
    
        # Origin alignment checks
        assert abs(bb_final.xmin - 0.0) < TOL, \
            f"X min: expected 0.0, got {bb_final.xmin:.4f}"
        assert abs(bb_final.ymin - 0.0) < TOL, \
            f"Y min: expected 0.0, got {bb_final.ymin:.4f}"
        assert abs(bb_final.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_final.zmin:.4f}"
    
        # Volume check
        l_area_check = total_width * total_height - (total_width - thickness) * (total_height - thickness)
        expected_vol_check = l_area_check * depth
        actual_vol_check = result.val().Volume()
        assert abs(actual_vol_check - expected_vol_check) < 0.1, \
            f"Volume: expected {expected_vol_check:.2f}, got {actual_vol_check:.2f}"
    
        # Face count: L-extrusion has 8 faces (6 outer + 2 inner corner faces)
        # Top face (1) + Bottom face (1) + 6 side faces = 8 total
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # All faces should be planar (no curves in an L-bracket)
        assert result.faces("%Plane").size() == 8, \
            f"Planar face count: expected 8, got {result.faces('%Plane').size()}"
    
        # Edge count: L-extrusion has 18 edges
        assert result.edges().size() == 18, \
            f"Edge count: expected 18, got {result.edges().size()}"
    
        # Vertex count: L-extrusion has 12 vertices
        assert result.vertices().size() == 12, \
            f"Vertex count: expected 12, got {result.vertices().size()}"
    
        # The L-shape should NOT fill the top-right corner
        # Point inside the missing corner: (total_width - 5, total_height - 5, depth/2)
        missing_corner_point = cq.Vector(total_width - 5, total_height - 5, depth / 2)
        assert not result.val().isInside(missing_corner_point), \
            f"Missing corner point {missing_corner_point} should be OUTSIDE the L-bracket"
    
        # Point inside the horizontal arm: (total_width - 5, thickness/2, depth/2)
        horiz_arm_point = cq.Vector(total_width - 5, thickness / 2, depth / 2)
        assert result.val().isInside(horiz_arm_point), \
            f"Horizontal arm point {horiz_arm_point} should be INSIDE the L-bracket"
    
        # Point inside the vertical arm: (thickness/2, total_height - 5, depth/2)
        vert_arm_point = cq.Vector(thickness / 2, total_height - 5, depth / 2)
        assert result.val().isInside(vert_arm_point), \
            f"Vertical arm point {vert_arm_point} should be INSIDE the L-bracket"
    
        # Center of mass Z should be at depth/2
        com_final = cq.Shape.centerOfMass(result.val())
        assert abs(com_final.z - depth / 2) < TOL, \
            f"Center of mass Z: expected {depth/2:.2f}, got {com_final.z:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672291/gpt_generated.stl')
