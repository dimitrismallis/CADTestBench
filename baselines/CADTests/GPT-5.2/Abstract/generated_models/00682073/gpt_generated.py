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
        base_x = 90.0   # base length (X)
        base_y = 60.0   # base width  (Y)
        base_z = 20.0   # thickness (Z)
    
        # Cutout rectangle: longer side ~ 2/3 of larger side of base (base_x)
        cut_x = (2.0 / 3.0) * base_x  # 60 mm
        cut_y = 20.0                  # depth of the U opening in Y
    
        # --- Step 1: Base rectangular sketch and extrude ---
        result = cq.Workplane("XY").rect(base_x, base_y).extrude(base_z)
    
        # --- Step 2: Cutout rectangle on top face, centered in X and attached to the top edge in Y ---
        # Base is centered, so top edge is at y=+base_y/2.
        # Place cut rectangle center so its top side touches that edge.
        cut_center_y = base_y / 2.0 - cut_y / 2.0
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0.0, cut_center_y)
            .rect(cut_x, cut_y)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should remain base dimensions
        assert abs(bb.xlen - base_x) < TOL, f"Overall X: expected {base_x}, got {bb.xlen}"
        assert abs(bb.ylen - base_y) < TOL, f"Overall Y: expected {base_y}, got {bb.ylen}"
        assert abs(bb.zlen - base_z) < TOL, f"Overall Z: expected {base_z}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base volume minus through-cut volume
        base_vol = base_x * base_y * base_z
        cut_vol = cut_x * cut_y * base_z
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # All faces should be planar (pure prismatic model)
        n_faces = result.faces().size()
        n_planar = result.faces("%Plane").size()
        assert n_planar == n_faces, f"All faces planar: expected {n_faces}, got planar {n_planar}"
    
        # No cylindrical faces expected
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        # Planar face count should be 10 for this open-to-edge through-cut (kernel result observed)
        # Keep as a deterministic check for this construction.
        assert n_planar == 10, f"Planar faces: expected 10, got {n_planar}"
    
        # Check that the cut created exactly 3 internal vertical wall faces:
        # - vertical planar faces are perpendicular to Z => selector "#Z"
        # - internal ones are not at the bounding box min/max X or Y (within tolerance)
        internal_vertical = []
        for f in result.faces("%Plane").faces("#Z").vals():
            c = f.CenterOfBoundBox()
            # filter out the four outer side faces at x=±base_x/2 or y=±base_y/2
            on_outer_x = (abs(c.x - bb.xmin) < 1e-3) or (abs(c.x - bb.xmax) < 1e-3)
            on_outer_y = (abs(c.y - bb.ymin) < 1e-3) or (abs(c.y - bb.ymax) < 1e-3)
            if not (on_outer_x or on_outer_y):
                internal_vertical.append(f)
        assert len(internal_vertical) == 3, (
            f"Internal vertical wall faces from cut: expected 3, got {len(internal_vertical)}"
        )
    
        # Containment checks to ensure cutout placement:
        # Point in removed region should be outside solid.
        p_cut = (0.0, base_y / 2.0 - cut_y / 2.0, base_z / 2.0)
        assert not solid.isInside(p_cut, tolerance=1e-6), (
            f"Cutout region point expected outside solid, got inside at {p_cut}"
        )
    
        # Point in left leg area should remain inside.
        p_left_leg = (-base_x / 2.0 + 5.0, base_y / 2.0 - cut_y / 2.0, base_z / 2.0)
        assert solid.isInside(p_left_leg, tolerance=1e-6), (
            f"Left leg point expected inside solid, got outside at {p_left_leg}"
        )
    
        # Point in bottom bridge (below the cutout in Y) should remain inside.
        p_bridge = (0.0, -base_y / 2.0 + 5.0, base_z / 2.0)
        assert solid.isInside(p_bridge, tolerance=1e-6), (
            f"Bridge point expected inside solid, got outside at {p_bridge}"
        )
    
        # Symmetry in X: cut is centered in X so center of mass X should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00682073/gpt_generated.stl')
