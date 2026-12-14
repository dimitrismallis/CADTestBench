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
        # --- Parameters (mm) ---
        bottom_width = 60.0   # longer base of trapezium
        top_width = 30.0      # shorter base of trapezium
        trap_height = 20.0    # height in Y direction
        extrude_len = 200.0   # "large amount" extrusion in Z direction
    
        assert bottom_width > top_width > 0
        assert trap_height > 0
        assert extrude_len > 0
    
        # --- Step 1: Create an isosceles trapezium sketch on XY plane ---
        # Centered about X=0 for clear symmetry:
        # bottom base lies at y=0, top base at y=trap_height
        x0b, x1b = -bottom_width / 2.0, bottom_width / 2.0
        x0t, x1t = -top_width / 2.0, top_width / 2.0
        yb, yt = 0.0, trap_height
    
        trapezium = (
            cq.Workplane("XY")
            .moveTo(x0b, yb)
            .lineTo(x1b, yb)
            .lineTo(x1t, yt)
            .lineTo(x0t, yt)
            .close()
        )
    
        # --- Step 2: Extrude to form a long trapezoidal prism ---
        result = trapezium.extrude(extrude_len)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box:
        # X spans bottom_width (largest of the two widths)
        # Y spans trap_height
        # Z spans extrude_len, with base on Z=0 by default for extrude from XY plane
        assert abs(bb.xlen - bottom_width) < TOL, f"X length: expected {bottom_width}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < TOL, f"Y length: expected {trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_len) < TOL, f"Z length: expected {extrude_len}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_len) < TOL, f"Z max: expected {extrude_len}, got {bb.zmax}"
    
        # Topology expectations for an extruded trapezium:
        # 2 planar end faces + 4 planar side faces = 6 planar faces total
        assert result.faces("%Plane").size() == 6, (
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check:
        # Area of trapezium = (h * (a + b))/2
        trap_area = trap_height * (bottom_width + top_width) / 2.0
        expected_vol = trap_area * extrude_len
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Symmetry / centroid checks:
        # Isosceles trapezium extruded uniformly => centroid x should be ~0.
        c = cq.Shape.centerOfMass(solid)
        assert abs(c.x - 0.0) < TOL, f"Center of mass X: expected 0.0, got {c.x}"
        # Z centroid should be at mid-extrusion
        assert abs(c.z - extrude_len / 2.0) < TOL, f"Center of mass Z: expected {extrude_len/2.0}, got {c.z}"
    
        # Containment sanity: pick a point near the middle, should be inside
        assert solid.isInside((0, trap_height/2.0, extrude_len/2.0), tolerance=1e-6), (
            "Containment: expected midpoint to be inside solid, but it was outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998283/gpt_generated.stl')
