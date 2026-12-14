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
        plate_len = 80.0
        plate_wid = 30.0
        thickness = 6.0
    
        cyl_d = 10.0
        cyl_r = cyl_d / 2.0
        cyl_h = thickness
    
        # Place cylinders "on one side" (towards +Y) and at one end (towards +X)
        end_margin_x = 12.0          # distance from +X edge to cylinder centers
        side_margin_y = 9.0          # distance from +Y edge to cylinder centers
        cyl_spacing = 14.0           # center-to-center spacing along X
    
        # Derived cylinder center positions (on top face workplane coordinates)
        x_end_center = plate_len / 2.0 - end_margin_x
        y_side_center = plate_wid / 2.0 - side_margin_y
        cyl_centers = [
            (x_end_center - cyl_spacing / 2.0, y_side_center),
            (x_end_center + cyl_spacing / 2.0, y_side_center),
        ]
    
        # --- Step 1: Sketch long rectangle and extrude into a plate ---
        result = cq.Workplane("XY").rect(plate_len, plate_wid).extrude(thickness)
    
        # --- Step 2: On the top face, sketch two circles near one end and extrude to form cylinders ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(cyl_centers)
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size: cylinders don't extend in X/Y beyond plate, but add height on Z
        assert abs(bb.xlen - plate_len) < TOL, f"Overall X length: expected {plate_len}, got {bb.xlen}"
        assert abs(bb.ylen - plate_wid) < TOL, f"Overall Y length: expected {plate_wid}, got {bb.ylen}"
        assert abs(bb.zlen - (thickness + cyl_h)) < TOL, f"Overall Z height: expected {thickness + cyl_h}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check: plate + 2 cylinders (no overlaps beyond shared face)
        expected_vol = (plate_len * plate_wid * thickness) + (2.0 * math.pi * (cyl_r ** 2) * cyl_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face type sanity:
        #  - 2 cylindrical side faces (one per cylinder)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two cylinder sides), got {cyl_faces}"
    
        #  - Planar faces: plate has 6, each cylinder adds 1 top planar face (their bottoms are merged away)
        planar_faces = result.faces("%PLANE").size()
        assert planar_faces == 8, f"Planar faces: expected 8 (plate 6 + 2 cylinder tops), got {planar_faces}"
    
        # Ensure two distinct towers exist: vertical line through each cylinder center should intersect
        # 4 faces total: cylinder top plane, cylinder side, and (typically) plate top and plate bottom.
        # (At minimum it must hit the cylinder top face and the plate bottom face.)
        for i, (cx, cy) in enumerate(cyl_centers):
            p = (cx, cy, bb.zmax + 1.0)
            faces_hit = solid.facesIntersectedByLine(p, (0, 0, -1))
            assert len(faces_hit) >= 2, (
                f"Cylinder {i} vertical probe: expected at least 2 intersected faces, got {len(faces_hit)}"
            )
    
            # Probe a point inside the cylinder volume above the plate top
            inside_pt = (cx, cy, thickness + cyl_h * 0.5)
            assert solid.isInside(inside_pt, tolerance=1e-6), (
                f"Cylinder {i} containment: expected point {inside_pt} to be inside solid"
            )
    
        # Point above plate away from cylinders should be outside
        outside_pt = (0.0, 0.0, thickness + cyl_h * 0.5)
        assert not solid.isInside(outside_pt, tolerance=1e-6), (
            f"Outside check: expected point {outside_pt} to be outside solid"
        )
    
        # Symmetry in X: the two cylinders are placed symmetrically about x_end_center
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 2.0, f"Center of mass Y: expected near 0 due to symmetric plate, got {com.y}"
        assert abs(com.x) < 2.0, f"Center of mass X: expected near 0 (plate dominates), got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00986814/gpt_generated.stl')
