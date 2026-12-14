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
        cyl_d = 50.0
        cyl_r = cyl_d / 2.0
        cyl_h = 30.0
    
        rect_w = 0.8 * cyl_d                 # ~4/5 diameter
        rect_h = 0.1 * rect_w                # ~1/10 of width
        rect_extrude = 0.5 * cyl_h           # ~half cylinder height
    
        # --- Step 1: Base cylinder (circle -> extrude) ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Step 2: Centered thin rectangle on top face ---
        # --- Step 3: Extrude rectangle upward (additive) to form boss ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect_w, rect_h, centered=True)
            .extrude(rect_extrude, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: X/Y should match cylinder diameter (boss is narrower), Z is cyl_h + rect_extrude
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X len: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y len: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - (cyl_h + rect_extrude)) < TOL, (
            f"Overall Z len: expected {cyl_h + rect_extrude}, got {bb.zlen}"
        )
    
        # Bounding-box centering (geometric center), not center-of-mass
        bb_center = solid.CenterOfBoundBox()
        assert abs(bb_center.x) < TOL and abs(bb_center.y) < TOL, (
            f"BB center XY: expected ~(0,0), got ({bb_center.x},{bb_center.y})"
        )
        assert abs(bb_center.z - (cyl_h + rect_extrude) / 2.0) < TOL, (
            f"BB center Z: expected {(cyl_h + rect_extrude)/2.0}, got {bb_center.z}"
        )
    
        # Center of mass should be above the cylinder-only midpoint due to the extra boss on top
        com = cq.Shape.centerOfMass(solid)
        assert com.z > (cyl_h / 2.0), f"COM Z: expected > {cyl_h/2.0}, got {com.z}"
    
        # Volume: cylinder + rectangular prism (they only share an interface at z=cyl_h)
        expected_vol = (math.pi * cyl_r**2 * cyl_h) + (rect_w * rect_h * rect_extrude)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face type checks: exactly one cylindrical side face from the base cylinder
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Planar faces: cylinder bottom, cylinder top exposed ring, boss top, and 4 boss side faces -> total 7
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 7, f"Planar faces: expected 7, got {planar_faces}"
    
        # Z locations: bottom at 0, top at cyl_h + rect_extrude
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (cyl_h + rect_extrude)) < TOL, f"Z max: expected {cyl_h + rect_extrude}, got {bb.zmax}"
    
        # Boss sides: 4 vertical planar faces (perpendicular to Z axis)
        vertical_planar_faces = result.faces("%Plane").faces("#Z").size()
        assert vertical_planar_faces == 4, f"Vertical planar faces (boss sides): expected 4, got {vertical_planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672355/gpt_generated.stl')
