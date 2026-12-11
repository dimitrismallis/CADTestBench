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
        L = 80.0   # overall length in X
        W = 50.0   # overall width in Y
        T = 10.0   # thickness in Z
        hole_d = 12.0
        hole_offset_x = -8.0  # negative => closer to left side (<X)
    
        # --- Step 1: Create rectangle profile on XY plane ---
        # Centered rectangle so the overall BB is symmetric about origin
        result = cq.Workplane("XY").rect(L, W)
    
        # --- Step 2: Extrude the rectangle to make a plate ---
        result = result.extrude(T)
    
        # --- Step 3: Add an offset circular through-hole (closer to left side) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(hole_offset_x, 0)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z length: expected {T}, got {bb.zlen}"
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2}"
        assert abs((bb.ymin + bb.ymax) / 2) < TOL, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - T) < TOL, f"BB zmax: expected {T}, got {bb.zmax}"
    
        # Topology/feature checks
        cyl_faces = result.faces("%Cylinder")
        assert cyl_faces.size() == 1, f"Cylindrical faces (through-hole wall): expected 1, got {cyl_faces.size()}"
    
        # Hole position check: the cylindrical face's bounding box center should match the hole axis
        cyl_center = cyl_faces.val().CenterOfBoundBox()
        assert abs(cyl_center.x - hole_offset_x) < TOL, f"Hole axis X: expected {hole_offset_x}, got {cyl_center.x}"
        assert abs(cyl_center.y - 0.0) < TOL, f"Hole axis Y: expected 0, got {cyl_center.y}"
    
        # Ensure it is closer to left than right: distance to left face is smaller than to right face
        left_dist = (hole_offset_x - (-L/2.0))  # from left side at -L/2 to hole axis
        right_dist = ((L/2.0) - hole_offset_x)  # from hole axis to right side at +L/2
        assert left_dist < right_dist, f"Hole offset direction: expected closer to left (left_dist < right_dist), got left_dist={left_dist}, right_dist={right_dist}"
    
        # Volume check (analytical)
        plate_vol = L * W * T
        hole_vol = math.pi * (hole_d / 2.0) ** 2 * T
        expected_vol = plate_vol - hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Sanity: a point on the hole axis should be outside (in the void), while a point away should be inside
        assert not solid.isInside((hole_offset_x, 0, T/2.0), tolerance=1e-6), (
            "Containment: expected hole-axis midpoint to be outside solid (in hole void)"
        )
        assert solid.isInside((L/4.0, 0, T/2.0), tolerance=1e-6), (
            "Containment: expected interior point away from hole to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670231/gpt_generated.stl')
