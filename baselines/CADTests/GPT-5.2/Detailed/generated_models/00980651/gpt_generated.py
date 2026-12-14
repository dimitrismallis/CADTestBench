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
        side_len = 1.47802
        hex_height = 0.5
    
        cyl_d = 1.2
        cyl_r = cyl_d / 2.0
        cyl_height = 0.25  # half the hexagon height as requested
    
        # Regular hex geometry:
        # For a regular hexagon, circumradius R equals side length s.
        hex_R = side_len
        hex_polygon_diameter = 2.0 * hex_R  # CadQuery polygon() takes circumdiameter
    
        # --- Step 1: Hexagon prism (extrude in +Z from XY plane) ---
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_polygon_diameter)
            .extrude(hex_height)
        )
    
        # --- Step 2: Cylinder on top face, extruded to half the hex height ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_height)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall Z should be hex_height + cyl_height
        expected_z = hex_height + cyl_height
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Overall XY should be governed by the hexagon: across flats = sqrt(3)*s, across corners = 2*s.
        # Bounding box of point-up regular hex is 2*s in X and sqrt(3)*s in Y (or swapped depending on orientation).
        # polygon() creates a vertex on +X (point-up), so:
        expected_x = 2.0 * side_len
        expected_y = math.sqrt(3.0) * side_len
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
    
        # Stacking: bottom should be at z=0 (extrude from XY), top at z=expected_z
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
    
        # Centering in X/Y
        c_bb = solid.CenterOfBoundBox()
        assert abs(c_bb.x - 0.0) < TOL, f"BB center X: expected 0.0, got {c_bb.x}"
        assert abs(c_bb.y - 0.0) < TOL, f"BB center Y: expected 0.0, got {c_bb.y}"
        assert abs(c_bb.z - expected_z / 2.0) < TOL, f"BB center Z: expected {expected_z/2.0}, got {c_bb.z}"
    
        # Cylinder faces: 1 cylindrical side face expected (external cylinder)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer cylinder), got {cyl_faces}"
    
        # Planar faces:
        # Hex prism contributes: bottom (1), 6 side faces (6), plus the top becomes partially covered but remains planar (1 planar face with inner circular boundary).
        # Cylinder contributes: top planar face (1). Total planar faces = 1(bottom) + 6(sides) + 1(top annulus) + 1(cyl top) = 9.
        planar_faces = result.faces("%PLANE").size()
        assert planar_faces == 9, f"Planar faces: expected 9, got {planar_faces}"
    
        # Solid count: should be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: V = V_hex_prism + V_cyl
        # Area of regular hexagon with side s: (3*sqrt(3)/2)*s^2
        hex_area = (3.0 * math.sqrt(3.0) / 2.0) * (side_len ** 2)
        expected_vol = hex_area * hex_height + (math.pi * cyl_r**2 * cyl_height)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Sanity: a point above hex but below cylinder side radius should be inside cylinder volume region
        # Choose point at z = hex_height + cyl_height/2 and x = 0.1, y = 0.1 (inside cylinder radius 0.6)
        assert solid.isInside((0.1, 0.1, hex_height + cyl_height / 2.0), tolerance=1e-6), \
            "Containment: expected point inside combined solid, but it was outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00980651/gpt_generated.stl')
