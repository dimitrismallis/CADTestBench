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
        side = 20.0          # square side length
        thickness = 2.0      # slight extrusion thickness
        hole_d = 1.0         # very small hole diameter
    
        # --- Step 1: Sketch a square and slightly extrude it ---
        result = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # --- Step 2: Create a very small hole in the center of the square (through-hole) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - side) < TOL, f"Overall X: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Placement: centered in X/Y, extruded from Z=0 to Z=thickness
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"Centered X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Centered Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face types / counts
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert planar_faces == 6, f"Planar faces: expected 6, got {planar_faces}"
        assert cyl_faces == 1, f"Cylindrical faces (through-hole): expected 1, got {cyl_faces}"
    
        # Volume check: prism volume minus cylindrical hole volume
        expected_vol = (side * side * thickness) - (math.pi * (hole_d / 2.0) ** 2 * thickness)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f} (rel err {rel_err:.6g})"
    
        # Center of mass symmetry check
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected 0, got {com.y}"
        assert abs(com.z - thickness / 2.0) < TOL, f"COM Z: expected {thickness/2.0}, got {com.z}"
    
        # Hole presence via point containment checks on mid-plane:
        zmid = thickness / 2.0
        r = hole_d / 2.0
    
        # Center should be void (not inside the solid)
        assert solid.isInside((0.0, 0.0, zmid), tolerance=1e-6) is False, (
            f"Center void check: expected center to be outside solid (hole present), got inside at z={zmid}"
        )
    
        # A point just outside the hole radius but still well within the square should be inside the solid
        probe_r = r + 0.25  # 0.25mm outside hole wall
        assert probe_r < side / 2.0 - 1.0, "Probe point too close to outer boundary; adjust parameters."
        assert solid.isInside((probe_r, 0.0, zmid), tolerance=1e-6) is True, (
            f"Material check: expected point outside hole to be inside solid, got outside at x={probe_r}, z={zmid}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672804/gpt_generated.stl')
