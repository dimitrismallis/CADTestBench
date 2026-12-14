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
        L = 140.0          # overall length (X)
        W = 30.0           # overall width (Y)
        T = 6.0            # thickness (Z)
    
        hole_d = 8.0
        hole_inset_from_end_center = 5.0
    
        end_radius = W / 2.0
        end_center_x = (L / 2.0) - end_radius
    
        hole_x_right = end_center_x - hole_inset_from_end_center
        hole_x_left = -end_center_x + hole_inset_from_end_center
    
        # --- Step 1: Capsule plate ---
        result = cq.Workplane("XY").slot2D(L, W, angle=0).extrude(T)
    
        # --- Step 2: Two through holes ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x_left, 0.0), (hole_x_right, 0.0)])
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall length (X): expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y): expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall thickness (Z): expected {T}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        capsule_area = (L - W) * W + math.pi * (end_radius ** 2)
        expected_vol = capsule_area * T - 2.0 * math.pi * (hole_d / 2.0) ** 2 * T
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        cyl_faces = result.faces("%Cylinder").vals()
        assert len(cyl_faces) >= 4, f"Total cylindrical faces: expected at least 4, got {len(cyl_faces)}"
    
        hole_r = hole_d / 2.0
        end_r = W / 2.0
    
        def cyl_radius(face) -> float:
            # Face provides a private adaptor accessor in this CadQuery build.
            return face._geomAdaptor().Circle().Radius()
    
        hole_cyl_faces = [f for f in cyl_faces if abs(cyl_radius(f) - hole_r) < 1e-3]
        end_cyl_faces = [f for f in cyl_faces if abs(cyl_radius(f) - end_r) < 1e-3]
    
        assert len(hole_cyl_faces) == 2, (
            f"Hole cylindrical faces: expected 2 (radius {hole_r}), got {len(hole_cyl_faces)}"
        )
        assert len(end_cyl_faces) == 2, (
            f"End cylindrical faces: expected 2 (radius {end_r}), got {len(end_cyl_faces)}"
        )
    
        # Hole position check
        hole_centers = [f.CenterOfBoundBox() for f in hole_cyl_faces]
        xs = sorted([c.x for c in hole_centers])
        assert abs(xs[0] - hole_x_left) < 0.2, f"Left hole X: expected ~{hole_x_left}, got {xs[0]}"
        assert abs(xs[1] - hole_x_right) < 0.2, f"Right hole X: expected ~{hole_x_right}, got {xs[1]}"
    
        # Symmetry about Y=0 plane
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0 (symmetry), got {com.y}"
    
        # Containment sanity
        mid_z = bb.zmin + T / 2.0
        assert not solid.isInside((hole_x_left, 0.0, mid_z), tolerance=1e-6), (
            "Containment: expected left hole axis point to be outside solid (void), but it is inside"
        )
        assert not solid.isInside((hole_x_right, 0.0, mid_z), tolerance=1e-6), (
            "Containment: expected right hole axis point to be outside solid (void), but it is inside"
        )
        assert solid.isInside((0.0, 0.0, mid_z), tolerance=1e-6), (
            "Containment: expected mid-body point to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00032961/gpt_generated.stl')
