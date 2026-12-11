import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids: {solids}")
        print(f"[{tag}] BoundingBox (xlen, ylen, zlen): ({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
        print(f"[{tag}] Volume: {vol:.3f}")
        print(f"[{tag}] Faces: {faces}, Edges: {edges}")
    
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-3 and abs(bb.ylen - ey) < 1e-3 and abs(bb.zlen - ez) < 1e-3)
            print(f"[{tag}] Expected dims: ({ex:.3f}, {ey:.3f}, {ez:.3f})")
            print(f"[{tag}] {'PASS' if ok_dims else 'MISMATCH: dimensions differ'}")
    
        if expected_vol is not None:
            ok_vol = abs(vol - expected_vol) / max(expected_vol, 1e-9) < 0.01
            print(f"[{tag}] Expected volume: {expected_vol:.3f}")
            print(f"[{tag}] {'PASS' if ok_vol else 'MISMATCH: volume differs (>1%)'}")
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        OD = 30.0                 # outer diameter
        L1 = 20.0                 # length of first half (smaller hole)
        L2 = 20.0                 # length of second half (larger hole)
    
        ID_large = 18.0           # larger inner diameter
        ID_small = (2.0/3.0) * ID_large  # approximately 2/3 of large
    
        r_o = OD / 2.0
        r_i1 = ID_small / 2.0
        r_i2 = ID_large / 2.0
    
        # --- Step 1: First half pipe (smaller hole) as annulus extrude ---
        # Sketch: outer circle; subtract inner circle; extrude L1
        part = (
            cq.Workplane("XY")
            .circle(r_o)
            .circle(r_i1)   # second circle creates inner wire; resulting face is annulus
            .extrude(L1)
        )
    
        # --- Debug: Step 1 ---
        expected_vol_1 = math.pi * (r_o**2 - r_i1**2) * L1
        _print_state(
            "Step 1 - First half (small bore) extruded",
            part,
            expected_dims=(OD, OD, L1),
            expected_vol=expected_vol_1
        )
        print(f"[Step 1 - First half] Cylindrical faces: {part.faces('%Cylinder').size()} (expected: >=2 for OD + ID)")
    
        # --- Step 2: Second half pipe at +Z end (larger hole) as annulus extrude ---
        # Workplane on top end; sketch same OD and larger ID; extrude L2 (fused)
        part = (
            part
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(r_o)
            .circle(r_i2)
            .extrude(L2, combine=True)
        )
    
        # --- Debug: Step 2 ---
        expected_vol_2 = math.pi * (r_o**2 - r_i2**2) * L2
        expected_vol_total = expected_vol_1 + expected_vol_2
        _print_state(
            "Step 2 - Second half (large bore) extruded",
            part,
            expected_dims=(OD, OD, L1 + L2),
            expected_vol=expected_vol_total
        )
        print(f"[Step 2 - Combined] Cylindrical faces: {part.faces('%Cylinder').size()} (expected: >=3; OD plus two different IDs)")
        print(f"[Step 2 - Combined] Planar faces: {part.faces('%Plane').size()} (expected: likely 4: two ends + two internal step faces)")
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = part.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall size checks
        assert abs(bb.xlen - OD) < TOL, f"Overall X size: expected {OD}, got {bb.xlen}"
        assert abs(bb.ylen - OD) < TOL, f"Overall Y size: expected {OD}, got {bb.ylen}"
        assert abs(bb.zlen - (L1 + L2)) < TOL, f"Overall Z size: expected {L1+L2}, got {bb.zlen}"
    
        # Ratio check (small is 2/3 of large)
        ratio = ID_small / ID_large
        assert abs(ratio - (2.0/3.0)) < 1e-9, f"ID ratio: expected {2/3}, got {ratio}"
    
        # Volume check (outer cylinder minus two different inner cylinders by segment length)
        expected_vol = math.pi * (r_o**2 - r_i1**2) * L1 + math.pi * (r_o**2 - r_i2**2) * L2
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume: expected ~{expected_vol}, got {vol}"
    
        # Should be one solid
        assert part.solids().size() == 1, f"Solids: expected 1, got {part.solids().size()}"
    
        # Must have cylindrical faces for OD and both IDs (at least 3 cylindrical faces)
        cyl_faces = part.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected >=3 (OD + 2 IDs), got {cyl_faces}"
    
        # Hollow through entire length (there must be no material at the centerline)
        # Check two points along axis are NOT inside the solid.
        assert not solid.isInside((0, 0, L1 * 0.5)), "Containment: expected center of small-bore section to be void, but point is inside solid"
        assert not solid.isInside((0, 0, L1 + L2 * 0.5)), "Containment: expected center of large-bore section to be void, but point is inside solid"
    
        # Confirm material exists between ID and OD in both halves
        # Pick radius halfway in wall for each half.
        mid_r1 = (r_o + r_i1) / 2.0
        mid_r2 = (r_o + r_i2) / 2.0
        assert solid.isInside((mid_r1, 0, L1 * 0.5)), "Containment: expected wall material in first half, but point is not inside solid"
        assert solid.isInside((mid_r2, 0, L1 + L2 * 0.5)), "Containment: expected wall material in second half, but point is not inside solid"
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00039681/gpt_generated.stl')
