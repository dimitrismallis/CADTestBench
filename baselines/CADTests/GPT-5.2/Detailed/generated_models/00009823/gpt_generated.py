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
        side = 1.5
        height = 0.016238
    
        # For a regular hexagon: circumradius R = side length
        R = side
        # CadQuery polygon(diameter=...) uses circumscribed circle diameter
        hex_diam = 2.0 * R
    
        # --- Step 1: Create regular hexagon profile on XY plane ---
        wp = cq.Workplane("XY").polygon(6, hex_diam)
    
        # --- Step 2: Extrude to create hexagonal prism ---
        result = wp.extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected bounding box:
        # - Across corners (xlen, since polygon has a vertex on +X and -X): 2R = 3.0
        # - Across flats (ylen): sqrt(3)*R = sqrt(3)*1.5
        # - Z extent: height (extruded from z=0 to z=height because profile is on XY plane)
        expected_xlen = 2.0 * R
        expected_ylen = math.sqrt(3.0) * R
        expected_zlen = height
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z length: expected {expected_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Volume check: area(hex) = (3*sqrt(3)/2)*side^2
        expected_area = (3.0 * math.sqrt(3.0) / 2.0) * (side ** 2)
        expected_vol = expected_area * height
        actual_vol = solid.Volume()
        # Tight relative tolerance since geometry is simple
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks:
        # Hex prism should have 8 faces: 2 planar caps + 6 planar side faces
        face_count = result.faces().size()
        assert face_count == 8, f"Face count: expected 8, got {face_count}"
    
        # All faces are planar for a straight extruded polygon
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 8, f"Planar faces: expected 8, got {plane_faces}"
    
        # Side faces are vertical planes (normals have z~0) => faces perpendicular to Z
        vertical_side_faces = result.faces("#Z").size()
        assert vertical_side_faces == 6, f"Vertical side faces (#Z): expected 6, got {vertical_side_faces}"
    
        # Edges: 6 top + 6 bottom + 6 vertical = 18
        edge_count = result.edges().size()
        assert edge_count == 18, f"Edge count: expected 18, got {edge_count}"
    
        # Exactly 6 vertical edges parallel to Z
        vert_edges = result.edges("|Z").size()
        assert vert_edges == 6, f"Vertical edges (|Z): expected 6, got {vert_edges}"
    
        # Center of mass should be centered in X/Y and at mid-height in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM x: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"COM y: expected 0, got {com.y}"
        assert abs(com.z - height / 2.0) < TOL, f"COM z: expected {height/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009823/gpt_generated.stl')
