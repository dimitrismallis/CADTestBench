import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        # Cylinder 1 (top)
        h1 = 0.248985
        d1 = 0.192096
        r1 = d1 / 2
    
        # Cylinder 2 (middle)
        h2 = 0.220645
        d2 = 0.13302
        r2 = d2 / 2
    
        # Cylinder 3 (bottom)
        h3 = 0.070261
        d3 = 0.250707
        r3 = d3 / 2
    
        # Through-hole
        h_total = h1 + h2 + h3  # = 0.539891
        d_hole = 0.098666
        r_hole = d_hole / 2
    
        # Stack from bottom to top:
        # Cylinder 3: z = 0 to h3
        # Cylinder 2: z = h3 to h3+h2
        # Cylinder 1: z = h3+h2 to h3+h2+h1
    
        z3_bottom = 0
        z3_top = h3
        z2_bottom = h3
        z2_top = h3 + h2
        z1_bottom = h3 + h2
        z1_top = h3 + h2 + h1
    
        # Create cylinder 3 (bottom, largest diameter)
        cyl3 = (
            cq.Workplane("XY")
            .workplane(offset=z3_bottom)
            .circle(r3)
            .extrude(h3)
        )
    
        # Create cylinder 2 (middle)
        cyl2 = (
            cq.Workplane("XY")
            .workplane(offset=z2_bottom)
            .circle(r2)
            .extrude(h2)
        )
    
        # Create cylinder 1 (top)
        cyl1 = (
            cq.Workplane("XY")
            .workplane(offset=z1_bottom)
            .circle(r1)
            .extrude(h1)
        )
    
        # Union all three cylinders
        assembly = cyl3.union(cyl2).union(cyl1)
    
        # Create through-hole centered at (0, 0, h_total/2), height = h_total
        hole = (
            cq.Workplane("XY")
            .workplane(offset=0)
            .circle(r_hole)
            .extrude(h_total)
        )
    
        # Cut the through-hole from the assembly
        result = assembly.cut(hole)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00003763/gpt_generated.stl')
