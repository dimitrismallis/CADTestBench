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
        rect_width   = 80.0   # X dimension
        rect_height  = 50.0   # Y dimension
        corner_rad   = 8.0    # fillet radius for rounded corners
        extrude_h    = 20.0   # extrusion height
    
        # --- Step 1: Create rounded rectangle profile using Sketch API ---
        # Build a rectangle sketch and fillet all 4 vertices to get rounded corners
        sketch = (
            cq.Sketch()
            .rect(rect_width, rect_height)
            .vertices()
            .fillet(corner_rad)
        )
    
        # --- Debug: Step 1 ---
        # Place the sketch on a workplane and inspect the stack
        profile_wp = cq.Workplane("XY").placeSketch(sketch)
        print(f"[Step 1 - Rounded Rect Profile] Stack size: {profile_wp.size()}")
        print(f"[Step 1 - Rounded Rect Profile] Stack item type: {type(profile_wp.val())}")
        # We can inspect the sketch faces count
        print(f"[Step 1 - Rounded Rect Profile] Sketch placed successfully on XY workplane")
        print(f"[Step 1 - Rounded Rect Profile] Parameters: width={rect_width}, height={rect_height}, corner_radius={corner_rad}")
    
        # --- Step 2: Extrude the rounded rectangle profile ---
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={rect_width:.2f}, y={rect_height:.2f}, z={extrude_h:.2f}")
    
        vol = result.val().Volume()
        # Approximate volume: full rect minus 4 square corners + 4 quarter-circle sectors
        # Each corner: remove a (r x r) square, add back a quarter circle of radius r
        # Net removal per corner = r^2 - (pi * r^2 / 4)
        corner_area_removed = 4 * (corner_rad**2 - math.pi * corner_rad**2 / 4)
        expected_vol = (rect_width * rect_height - corner_area_removed) * extrude_h
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
        print(f"[Step 2 - Extrude] Expected volume (approx): {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # Face counts
        total_faces  = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        cyl_faces    = result.faces("%Cylinder").size()
        top_faces    = result.faces(">Z").size()
        bot_faces    = result.faces("<Z").size()
        print(f"\n[Step 2 - Extrude] Total faces: {total_faces} (expected: 10)")
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 6 — top + bottom + 4 sides)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 4 — one per rounded corner)")
        print(f"[Step 2 - Extrude] Top faces (>Z): {top_faces} (expected: 1)")
        print(f"[Step 2 - Extrude] Bottom faces (<Z): {bot_faces} (expected: 1)")
        print(f"[Step 2 - Extrude] Face count: {'PASS' if total_faces == 10 else 'MISMATCH: face count wrong'}")
        print(f"[Step 2 - Extrude] Cylindrical faces: {'PASS' if cyl_faces == 4 else 'MISMATCH: cylindrical face count wrong'}")
    
        # Edge counts
        total_edges = result.edges().size()
        circ_edges  = result.edges("%Circle").size()
        print(f"\n[Step 2 - Extrude] Total edges: {total_edges} (expected: 24)")
        print(f"[Step 2 - Extrude] Circular edges: {circ_edges} (expected: 8 — 4 top + 4 bottom arcs)")
        print(f"[Step 2 - Extrude] Edge count: {'PASS' if total_edges == 24 else 'MISMATCH: edge count wrong'}")
    
        # Bounding box checks
        print(f"\n[Step 2 - Extrude] BBox X: {'PASS' if abs(bb2.xlen - rect_width) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Y: {'PASS' if abs(bb2.ylen - rect_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Z: {'PASS' if abs(bb2.zlen - extrude_h) < 0.1 else 'MISMATCH'}")
    
        # Center of mass — should be at (0, 0, extrude_h/2) due to symmetry
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Extrude] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        print(f"[Step 2 - Extrude] Expected CoM: (0.000, 0.000, {extrude_h/2:.3f})")
        print(f"[Step 2 - Extrude] CoM X: {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] CoM Y: {'PASS' if abs(com.y) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] CoM Z: {'PASS' if abs(com.z - extrude_h/2) < 0.01 else 'MISMATCH'}")
    
        # isInside checks — points that should be inside the solid
        center_pt  = (0.0, 0.0, extrude_h / 2)
        corner_pt  = (rect_width / 2, rect_height / 2, extrude_h / 2)   # outside (rounded corner)
        inside_pt  = (rect_width / 2 - corner_rad / 2, 0.0, extrude_h / 2)  # inside near edge
        solid_shape = result.val()
        print(f"\n[Step 2 - Extrude] Center point inside solid: {solid_shape.isInside(center_pt)} (expected: True)")
        print(f"[Step 2 - Extrude] Corner point outside solid: {not solid_shape.isInside(corner_pt)} (expected: True — corner is rounded away)")
        print(f"[Step 2 - Extrude] Near-edge point inside solid: {solid_shape.isInside(inside_pt)} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - rect_width)  < TOL, f"X dimension: expected {rect_width}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - rect_height) < TOL, f"Y dimension: expected {rect_height}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_h)   < TOL, f"Z dimension: expected {extrude_h}, got {bb.zlen:.4f}"
    
        # Bounding box extents (centered on XY, base at Z=0, top at Z=extrude_h)
        assert abs(bb.zmin - 0.0)        < TOL, f"Z min: expected 0.0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - extrude_h)  < TOL, f"Z max: expected {extrude_h}, got {bb.zmax:.4f}"
    
        # X and Y centered at 0
        assert abs(bb.xmin + rect_width  / 2) < TOL, f"X min: expected {-rect_width/2}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - rect_width  / 2) < TOL, f"X max: expected {rect_width/2}, got {bb.xmax:.4f}"
        assert abs(bb.ymin + rect_height / 2) < TOL, f"Y min: expected {-rect_height/2}, got {bb.ymin:.4f}"
        assert abs(bb.ymax - rect_height / 2) < TOL, f"Y max: expected {rect_height/2}, got {bb.ymax:.4f}"
    
        # Volume
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face counts
        assert result.faces().size()            == 10, f"Total faces: expected 10, got {result.faces().size()}"
        assert result.faces("%Plane").size()    == 6,  f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 4,  f"Cylindrical faces: expected 4, got {result.faces('%Cylinder').size()}"
        assert result.faces(">Z").size()        == 1,  f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size()        == 1,  f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        # Edge counts
        assert result.edges().size()           == 24, f"Total edges: expected 24, got {result.edges().size()}"
        assert result.edges("%Circle").size()  == 8,  f"Circular edges: expected 8, got {result.edges('%Circle').size()}"
    
        # Center of mass symmetry
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL,                   f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL,                   f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - extrude_h / 2) < TOL,  f"CoM Z: expected {extrude_h/2}, got {com.z:.4f}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # isInside checks
        assert solid_shape.isInside(center_pt),  f"Center point should be inside solid"
        assert not solid_shape.isInside(corner_pt), f"Exact corner point should be outside rounded solid"
        assert solid_shape.isInside(inside_pt),  f"Near-edge interior point should be inside solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00004154/gpt_generated.stl')
