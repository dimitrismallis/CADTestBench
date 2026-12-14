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
        # Parameters
        large_h = 0.75
        large_d = 0.470339
        large_r = large_d / 2  # 0.235169
    
        small_h = 0.082627
        small_d = 0.152542
        small_r = small_d / 2  # 0.076271
    
        tiny_h = 0.190678
        tiny_d = 0.075981
        tiny_r = tiny_d / 2  # 0.037990
    
        padding = 0.247881
    
        # The offset of the second cylinder from center of large cylinder
        # "positioned slightly below center" with padding from edge
        # offset = radius_large - padding (but this is negative, so it's slightly inside from edge)
        # Actually: the center of small cylinder is at distance (radius_large - padding) from center
        # but since padding > radius_large, let's interpret as:
        # offset_y = -(padding - large_r) = -(0.247881 - 0.235169) = -0.012712
        offset_y = -(padding - large_r)  # slightly below center (negative Y)
    
        # Large cylinder centered at origin
        large_cyl = cq.Workplane("XY").cylinder(large_h, large_r)
    
        # The top face of large cylinder is at z = large_h/2 = 0.375
        # Second cylinder protrudes from top face, offset in Y
        top_z = large_h / 2
    
        # Second cylinder: sits on top of large cylinder, offset in Y
        small_cyl = (
            cq.Workplane("XY")
            .workplane(offset=top_z)
            .center(0, offset_y)
            .circle(small_r)
            .extrude(small_h)
        )
    
        # Third cylinder: concentric with second, protrudes further outward
        # It sits on top of the second cylinder
        tiny_cyl = (
            cq.Workplane("XY")
            .workplane(offset=top_z)
            .center(0, offset_y)
            .circle(tiny_r)
            .extrude(tiny_h)
        )
    
        # Combine all three
        result = large_cyl.union(small_cyl).union(tiny_cyl)
    
        # Rotate entire assembly by -90 degrees around Y-axis
        result = result.rotate((0, 0, 0), (0, 1, 0), -90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670268/gpt_generated.stl')
