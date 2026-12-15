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
        # Create a cleaner letter "R" using the fluent API
        # Start with a base rectangle for the main vertical stroke
        result = cq.Workplane("XY").rect(4, 12).extrude(2)
    
        # Add the top curve of the R (semi-circle)
        top_curve = cq.Workplane("XY", origin=(2, 12, 0)).circle(2).extrude(2)
        result = result.union(top_curve)
    
        # Add the right vertical stroke (smaller rectangle)
        right_stroke = cq.Workplane("XY", origin=(4, 9, 0)).rect(2, 6).extrude(2)
        result = result.union(right_stroke)
    
        # Add the diagonal leg of the R
        leg = cq.Workplane("XY").workplane(offset=0).moveTo(4, 6).lineTo(6, 0).lineTo(4, 0).close().extrude(2)
        result = result.union(leg)
    
        # Create a cutout for the inner part of the R (the curved part)
        inner_cutout = cq.Workplane("XY", origin=(2, 12, 0)).circle(1).extrude(2)
        result = result.cut(inner_cutout)
    
        # Create a cutout for the inner straight part
        inner_rect_cutout = cq.Workplane("XY", origin=(2, 6, 0)).rect(2, 4).extrude(2)
        result = result.cut(inner_rect_cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520638/gpt_generated.stl')
