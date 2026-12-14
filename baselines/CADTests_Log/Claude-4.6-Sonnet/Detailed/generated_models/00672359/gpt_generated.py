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
        side = 0.32592       # square side length = triangle leg length
        extrude_h = 0.023387 # extrusion height
    
        # --- Step 1: Define the combined 2D profile (square + right triangle on top) ---
        # Square vertices: (0,0), (side,0), (side,side), (0,side)
        # Triangle attached to top edge of square:
        #   Right angle at (0, side), legs along x and y of length 'side'
        #   Triangle vertices: (0, side), (side, side), (0, 2*side)
        # Combined polygon (shared edge (0,side)-(side,side) is internal):
        #   (0, 0) -> (side, 0) -> (side, side) -> (0, 2*side) -> (0, 0)
        # This is a 4-vertex irregular quadrilateral (irregular rhombus)
    
        pts = [
            (0, 0),
            (side, 0),
            (side, side),
            (0, 2 * side),
        ]
    
        # Build the profile using a closed polyline
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1 - Profile and extrusion ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Extrusion] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Extrusion] Expected: x={side:.6f}, y={2*side:.6f}, z={extrude_h:.6f}")
        print(f"[Step 1 - Extrusion] xlen match: {'PASS' if abs(bb.xlen - side) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Extrusion] ylen match: {'PASS' if abs(bb.ylen - 2*side) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Extrusion] zlen match: {'PASS' if abs(bb.zlen - extrude_h) < 1e-4 else 'MISMATCH'}")
    
        # Volume: area of polygon * height
        # Polygon area = square area + triangle area = side^2 + 0.5*side^2 = 1.5*side^2
        poly_area = 1.5 * side * side
        expected_vol = poly_area * extrude_h
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Extrusion] Volume: {actual_vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Extrusion] Volume match: {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Face count: extruded polygon with 4 sides = 2 end faces + 4 side faces = 6 faces
        face_count = result.faces().size()
        print(f"[Step 1 - Extrusion] Face count: {face_count} (expected 6)")
        print(f"[Step 1 - Extrusion] Face count match: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # Edge count: 4-sided polygon extruded = 4 bottom + 4 top + 4 vertical = 12 edges
        edge_count = result.edges().size()
        print(f"[Step 1 - Extrusion] Edge count: {edge_count} (expected 12)")
        print(f"[Step 1 - Extrusion] Edge count match: {'PASS' if edge_count == 12 else 'MISMATCH'}")
    
        # Vertex count: 4 bottom + 4 top = 8 vertices
        vert_count = result.vertices().size()
        print(f"[Step 1 - Extrusion] Vertex count: {vert_count} (expected 8)")
        print(f"[Step 1 - Extrusion] Vertex count match: {'PASS' if vert_count == 8 else 'MISMATCH'}")
    
        # --- Debug: Check key geometry points ---
        # Bottom face should be at z=0, top face at z=extrude_h
        bb_zmin = bb.zmin
        bb_zmax = bb.zmax
        print(f"[Step 1 - Extrusion] Z range: {bb_zmin:.6f} to {bb_zmax:.6f}")
        print(f"[Step 1 - Extrusion] Z range match: {'PASS' if abs(bb_zmin) < 1e-5 and abs(bb_zmax - extrude_h) < 1e-5 else 'MISMATCH'}")
    
        # Check that the apex point (0, 2*side) is in the bounding box
        print(f"[Step 1 - Extrusion] Y max: {bb.ymax:.6f}, Expected: {2*side:.6f}")
        print(f"[Step 1 - Extrusion] Y max match: {'PASS' if abs(bb.ymax - 2*side) < 1e-4 else 'MISMATCH'}")
    
        # Check isInside for a point inside the square region
        pt_in_square = (side/2, side/2, extrude_h/2)
        in_square = result.val().isInside(pt_in_square)
        print(f"[Step 1 - Extrusion] Point in square region {pt_in_square}: {in_square} (expected True)")
    
        # Check isInside for a point inside the triangle region
        pt_in_tri = (side/4, side + side/4, extrude_h/2)
        in_tri = result.val().isInside(pt_in_tri)
        print(f"[Step 1 - Extrusion] Point in triangle region {pt_in_tri}: {in_tri} (expected True)")
    
        # Check isInside for a point outside (upper right corner of bounding box)
        pt_outside = (side * 0.9, side * 1.8, extrude_h/2)
        in_outside = result.val().isInside(pt_outside)
        print(f"[Step 1 - Extrusion] Point outside {pt_outside}: {in_outside} (expected False)")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - side) < TOL, f"X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * side) < TOL, f"Y length: expected {2*side}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Z length: expected {extrude_h}, got {bb.zlen}"
    
        # Z position checks
        assert abs(bb.zmin) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"Z max: expected {extrude_h}, got {bb.zmax}"
    
        # Volume check: 1.5 * side^2 * extrude_h
        poly_area = 1.5 * side * side
        expected_vol = poly_area * extrude_h
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: 6 faces (2 end caps + 4 side faces)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count: 12 edges
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: 8 vertices
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Planar faces: all 6 should be planar
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Containment checks
        assert result.val().isInside((side/2, side/2, extrude_h/2)), \
            "Point in square region should be inside the solid"
        assert result.val().isInside((side/4, side + side/4, extrude_h/2)), \
            "Point in triangle region should be inside the solid"
        assert not result.val().isInside((side * 0.9, side * 1.8, extrude_h/2)), \
            "Point in upper-right outside region should NOT be inside the solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672359/gpt_generated.stl')
