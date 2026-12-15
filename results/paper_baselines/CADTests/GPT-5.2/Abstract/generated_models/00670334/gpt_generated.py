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
        length = 80.0     # X
        width = 50.0      # Y
        thickness = 10.0  # Z (extrude distance, from Z=0 up to Z=thickness)
        hole_d = 20.0
    
        # --- Step 1: Sketch a rectangle on the XY plane (centered at origin) ---
        wp = cq.Workplane("XY").rect(length, width)
    
        # --- Step 2: Extrude the rectangle to create a solid plate ---
        result = wp.extrude(thickness)
    
        # --- Step 3: Add a circular through-hole at the center of the rectangle ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y length: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Placement: extrude starts at Z=0 by default, so bbox should be [0, thickness] in Z
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Centering / symmetry: X,Y centered at 0; Z center at thickness/2
        expected_center = (0.0, 0.0, thickness / 2.0)
        c = solid.Center()
        assert abs(c.x - expected_center[0]) < TOL and abs(c.y - expected_center[1]) < TOL and abs(c.z - expected_center[2]) < TOL, (
            f"Solid center: expected near {expected_center}, got ({c.x},{c.y},{c.z})"
        )
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - expected_center[0]) < TOL and abs(com.y - expected_center[1]) < TOL and abs(com.z - expected_center[2]) < TOL, (
            f"Center of mass: expected near {expected_center}, got ({com.x},{com.y},{com.z})"
        )
    
        # Hole presence: one cylindrical face from the through-hole wall
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (through-hole wall), got {cyl_faces}"
    
        # Planar faces: top and bottom, plus 4 sides = 6 planar faces total
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces == 6, f"Planar faces: expected 6 (top,bottom,4 sides), got {plane_faces}"
    
        # Circular edges: hole intersection with top and bottom = 2 circles
        circ_edges = result.edges("%CIRCLE").size()
        assert circ_edges == 2, f"Circular edges: expected 2 (hole rims), got {circ_edges}"
    
        # Volume check: box minus cylinder
        expected_vol = (length * width * thickness) - (math.pi * (hole_d / 2.0) ** 2 * thickness)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Sanity: only one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Containment sanity:
        # - Point on hole axis mid-height should be void
        # - Point near +X mid-height should be solid
        midz = thickness / 2.0
        assert not solid.isInside((0, 0, midz), tolerance=1e-6), (
            "Containment: expected point on hole axis at mid-height to be in the hole (not solid)"
        )
        assert solid.isInside((length * 0.45, 0, midz), tolerance=1e-6), (
            "Containment: expected point near +X at mid-height to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670334/gpt_generated.stl')
