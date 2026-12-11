import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        base_x = 80.0
        base_y = 50.0
        base_h = 12.0
    
        tier_x = 60.0
        tier_y = 30.0
        tier_h = 8.0
    
        # --- Step 1: Base rectangle sketch on XY, extrude up ---
        result = (
            cq.Workplane("XY")
            .rect(base_x, base_y)
            .extrude(base_h)
        )
    
        # --- Step 2: Smaller centered rectangle on top face, extrude up (additive) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(tier_x, tier_y)
            .extrude(tier_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box (should be base footprint, total height = base_h + tier_h)
        assert abs(bb.xlen - base_x) < TOL, f"Overall X: expected {base_x}, got {bb.xlen}"
        assert abs(bb.ylen - base_y) < TOL, f"Overall Y: expected {base_y}, got {bb.ylen}"
        assert abs(bb.zlen - (base_h + tier_h)) < TOL, f"Overall Z: expected {base_h + tier_h}, got {bb.zlen}"
    
        # Centered about origin in X/Y; Z should start at 0 and end at total height
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < TOL, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (base_h + tier_h)) < TOL, f"BB zmax: expected {base_h + tier_h}, got {bb.zmax}"
    
        # Volume check: sum of two rectangular prisms (they only meet at a face, no overlap volume)
        expected_vol = (base_x * base_y * base_h) + (tier_x * tier_y * tier_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Should be a single solid, all planar faces (no holes/fillets)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Faces count: stepped prism has 11 planar faces:
        # bottom (1) + tier top (1) + exposed base top ring (1) + 4 base sides + 4 tier sides = 11
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 11, f"Planar faces: expected 11, got {planar_faces}"
        assert result.faces().size() == 11, f"Total faces: expected 11, got {result.faces().size()}"
    
        # Feature-specific: ensure exactly 2 horizontal +Z faces (tier top + base-ring top)
        assert result.faces("+Z").size() == 2, f"+Z faces: expected 2, got {result.faces('+Z').size()}"
        assert result.faces("-Z").size() == 1, f"-Z faces: expected 1, got {result.faces('-Z').size()}"
    
        # Symmetry: center of mass should lie on X=0 and Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert 0.0 < com.z < (base_h + tier_h), f"Center of mass Z: expected between 0 and {base_h + tier_h}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997852/gpt_generated.stl')
