import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 20.0
        thickness = 4.0  # "small amount"
        inner_radius = outer_radius / 2.0
    
        # --- Step 1: Outer disk (circle sketch -> extrude) ---
        # Note: default extrude goes in +Z from the sketch plane (z=0..thickness).
        result = cq.Workplane("XY").circle(outer_radius).extrude(thickness)
    
        # --- Step 2: Center hole (radius = half of original circle), cut thru all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2 * outer_radius) < TOL, f"X size: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, f"Y size: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Thickness (Z): expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Centering checks (should be centered in X/Y; in Z it should be at thickness/2)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"Center X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"Center Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - thickness / 2.0) < TOL, f"Center Z: expected {thickness/2.0}, got {cbb.z}"
    
        # Volume check: outer cylinder minus inner cylinder
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology checks:
        # Planar faces should be: top annulus + bottom annulus = 2
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top/bottom), got {plane_faces}"
    
        # Cylindrical faces: outer side + inner hole wall = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD + hole), got {cyl_faces}"
    
        # Ensure there is exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Containment sanity:
        # Point on axis inside the hole should be outside the solid
        assert not solid.isInside((0, 0, thickness / 2.0), tolerance=1e-6), (
            "Containment: expected center axis point to be in the through-hole (outside solid), but it is inside."
        )
        # Point in the annulus should be inside the solid
        assert solid.isInside((inner_radius + 1.0, 0, thickness / 2.0), tolerance=1e-6), (
            "Containment: expected point in the annulus to be inside solid, but it is outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670817/gpt_generated.stl')
