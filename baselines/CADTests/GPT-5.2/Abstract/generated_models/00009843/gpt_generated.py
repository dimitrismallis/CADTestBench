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
        # ---------------- Parameters ----------------
        base_x = 80.0
        base_y = 50.0
        base_h = 6.0
    
        step_x = base_x - 10.0
        step_y = base_y
        step_h = 5.0
    
        trap_bottom_x = step_x + 4.0
        trap_top_x = trap_bottom_x + 10.0
        trap_y = 30.0
        trap_h = 8.0
    
        # ---------------- Step 1: Base rectangular prism ----------------
        result = cq.Workplane("XY").box(base_x, base_y, base_h, centered=(True, True, False))
    
        # ---------------- Step 2: Second rectangular prism on top ----------------
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(step_x, step_y)
            .extrude(step_h, combine=True)
        )
    
        # ---------------- Step 3: Vertically opposite isosceles trapezoid on top ----------------
        x1 = trap_bottom_x / 2.0
        x2 = trap_top_x / 2.0
        y1 = -trap_y / 2.0
        y2 = trap_y / 2.0
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .moveTo(-x1, y1)
            .lineTo(x1, y1)
            .lineTo(x2, y2)
            .lineTo(-x2, y2)
            .close()
            .extrude(trap_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 0.05
        COM_TOL = 0.2  # COM computations can drift slightly due to kernel tolerances
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = max(base_x, trap_top_x)
        expected_y = base_y
        expected_z = base_h + step_h + trap_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at Z=0: expected 0, got {bb.zmin}"
    
        assert abs(bb.xmin + bb.xmax) < TOL, f"Centered in X: expected symmetric bbox, got xmin {bb.xmin}, xmax {bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < TOL, f"Centered in Y: expected symmetric bbox, got ymin {bb.ymin}, ymax {bb.ymax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        trap_area = (trap_bottom_x + trap_top_x) * 0.5 * trap_y
        expected_vol = base_x * base_y * base_h + step_x * step_y * step_h + trap_area * trap_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        n_plane = result.faces("%Plane").size()
        n_faces = result.faces().size()
        assert n_plane == n_faces, f"All faces planar: expected plane faces == all faces ({n_faces}), got plane {n_plane}"
    
        bottom_faces = result.faces("<Z")
        assert bottom_faces.size() == 1, f"Bottom faces: expected 1, got {bottom_faces.size()}"
        bottom_z = bottom_faces.val().CenterOfBoundBox().z
        assert abs(bottom_z - 0.0) < TOL, f"Bottom face Z: expected ~0, got {bottom_z}"
    
        up_faces = result.faces("+Z").vals()
        assert len(up_faces) >= 3, f"Upward (+Z) faces: expected at least 3 (tops/shoulders), got {len(up_faces)}"
    
        up_zs = sorted([f.CenterOfBoundBox().z for f in up_faces])
        levels = []
        for z in up_zs:
            if not levels or abs(z - levels[-1]) > TOL:
                levels.append(z)
    
        expected_levels = [base_h, base_h + step_h, expected_z]
        assert len(levels) == 3, f"Distinct +Z face levels: expected 3, got {len(levels)} with levels {levels}"
        for i, (got, exp) in enumerate(zip(levels, expected_levels)):
            assert abs(got - exp) < TOL, f"+Z level {i}: expected {exp}, got {got}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < COM_TOL, f"COM X: expected ~0 (±{COM_TOL}), got {com.x}"
        assert abs(com.y) < COM_TOL, f"COM Y: expected ~0 (±{COM_TOL}), got {com.y}"
        assert 0.0 < com.z < expected_z, f"COM Z: expected between 0 and {expected_z}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009843/gpt_generated.stl')
