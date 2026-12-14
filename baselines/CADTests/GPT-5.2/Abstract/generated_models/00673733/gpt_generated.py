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
        R_outer = 30.0          # outer radius
        R_inner = 24.0          # inner (cut) radius
        offset_x = 5.0          # inner circle center offset in +X (keep inside outer)
        thickness = 8.0         # extrusion thickness in +Z
    
        # --- Step 1: Outer circle extruded to a cylinder ---
        outer = cq.Workplane("XY").circle(R_outer).extrude(thickness)
    
        # --- Step 2: Inner circle (offset) extruded and subtracted to create crescent ---
        inner = cq.Workplane("XY").center(offset_x, 0).circle(R_inner).extrude(thickness)
        result = outer.cut(inner)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Parameter regime for simple volume math (inner entirely inside outer)
        assert offset_x + R_inner <= R_outer + 1e-9, (
            f"Parameter constraint: expected inner fully inside outer; "
            f"offset_x+R_inner={offset_x+R_inner}, R_outer={R_outer}"
        )
    
        # Overall extents are still governed by the outer circle in both X and Y
        assert abs(bb.xlen - 2 * R_outer) < TOL, f"Overall X length: expected {2*R_outer}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R_outer) < TOL, f"Overall Y length: expected {2*R_outer}, got {bb.ylen}"
        assert abs(bb.xmin + R_outer) < TOL and abs(bb.xmax - R_outer) < TOL, (
            f"X extents: expected [-{R_outer}, +{R_outer}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + R_outer) < TOL and abs(bb.ymax - R_outer) < TOL, (
            f"Y extents: expected [-{R_outer}, +{R_outer}], got [{bb.ymin}, {bb.ymax}]"
        )
    
        # Z extents
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - thickness) < TOL, (
            f"Z extents: expected [0,{thickness}], got [{bb.zmin},{bb.zmax}]"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face types: 2 planar (top/bottom) + 2 cylindrical (outer boundary + inner cut)
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top/bottom), got {plane_faces}"
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Volume = (outer circle area - inner circle area) * thickness
        expected_area = math.pi * (R_outer**2 - R_inner**2)
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Containment sanity: a point at the inner circle center should be removed
        assert not solid.isInside((offset_x, 0, thickness / 2), tolerance=1e-6), (
            f"Containment: expected point at inner center ({offset_x},0,midZ) to be outside (cut away)"
        )
        # A point near the outer boundary away from the inner cut should remain inside
        assert solid.isInside((R_outer - 1.0, R_outer - 1.0, thickness / 2), tolerance=1e-6), (
            "Containment: expected point near outer boundary (29,29,midZ) to be inside"
        )
    
        # Center of mass should shift to negative X due to offset cut
        com = cq.Shape.centerOfMass(solid)
        assert com.x < 0.0, f"Center of mass X: expected negative, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00673733/gpt_generated.stl')
