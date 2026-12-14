import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        w = 60.0          # overall width of the rectangular base
        rect_h = 30.0     # height of the rectangular lower part
        roof_h = 20.0     # additional height for the roof peak above the rectangle
        prism_h = 40.0    # extrusion height (Z)
    
        total_h = rect_h + roof_h
    
        def make_profile(wp: cq.Workplane) -> cq.Workplane:
            # "House" pentagon: rectangle bottom + triangular roof
            return (
                wp.moveTo(-w / 2, 0)
                .lineTo(w / 2, 0)
                .lineTo(w / 2, rect_h)
                .lineTo(0, total_h)
                .lineTo(-w / 2, rect_h)
                .close()
            )
    
        # --- Step 1: Create and inspect the 2D profile via a 1mm test extrude ---
        test_h = 1.0
        test_solid = make_profile(cq.Workplane("XY")).extrude(test_h)
    
        # Measure the actual cross-sectional area from the top face of the test extrude
        top_face = test_solid.faces(">Z").val()
        measured_area = top_face.Area()
    
        # Analytical expected area
        expected_area = (w * rect_h) + (0.5 * w * roof_h)
        expected_vol1 = expected_area * test_h
        vol1 = test_solid.val().Volume()
        bb1 = test_solid.val().BoundingBox()
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Profile check via 1mm test extrude]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f})")
        print(f"  Expected approx (xlen,ylen,zlen): ({w:.2f}, {total_h:.2f}, {test_h:.2f})")
        print(f"  Measured top face area: {measured_area:.2f}")
        print(f"  Expected analytical area: {expected_area:.2f}")
        print(f"  Volume: {vol1:.2f}")
        print(f"  Expected volume (analytical area*1mm): {expected_vol1:.2f}")
        print(f"  Faces: {test_solid.faces().size()} (expected: 7)")
        print(
            "  " + (
                "PASS" if (
                    abs(bb1.xlen - w) < 0.05
                    and abs(bb1.ylen - total_h) < 0.05
                    and abs(bb1.zlen - test_h) < 0.05
                    and abs(measured_area - expected_area) / expected_area < 1e-6
                ) else "MISMATCH: profile geometry/area not as expected"
            )
        )
    
        # --- Step 2: Extrude to final pentagonal prism ---
        result = make_profile(cq.Workplane("XY")).extrude(prism_h)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_area * prism_h
        print("[Step 2 - Extruded pentagonal prism]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f})")
        print(f"  Expected approx (xlen,ylen,zlen): ({w:.2f}, {total_h:.2f}, {prism_h:.2f})")
        print(f"  Volume: {vol2:.2f}")
        print(f"  Expected volume (area*height): {expected_vol2:.2f}")
        print(f"  Solids: {result.solids().size()} (expected: 1)")
        print(f"  Planar faces: {result.faces('%Plane').size()} (expected: 7)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(
            "  " + (
                "PASS" if (
                    abs(bb2.xlen - w) < 0.05
                    and abs(bb2.ylen - total_h) < 0.05
                    and abs(bb2.zlen - prism_h) < 0.05
                ) else "MISMATCH: prism extents not as expected"
            )
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - w) < 0.05, f"X size: expected {w}, got {bb.xlen}"
        assert abs(bb.ylen - total_h) < 0.05, f"Y size: expected {total_h}, got {bb.ylen}"
        assert abs(bb.zlen - prism_h) < 0.05, f"Z size: expected {prism_h}, got {bb.zlen}"
    
        assert abs(bb.ymin - 0.0) < 0.05, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.zmin - 0.0) < 0.05, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.xmin - (-w / 2)) < 0.05, f"X min: expected {-w/2}, got {bb.xmin}"
        assert abs(bb.xmax - (w / 2)) < 0.05, f"X max: expected {w/2}, got {bb.xmax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 7, f"Planar faces: expected 7, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        expected_vol = expected_area * prism_h
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x - 0.0) < TOL, f"CenterOfBoundBox X: expected 0, got {cbb.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670105/gpt_generated.stl')
