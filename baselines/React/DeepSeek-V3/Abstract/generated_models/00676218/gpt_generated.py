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
        # Create base square (20x20mm) and extrude 5mm
        result = cq.Workplane("XY").rect(20, 20).extrude(5)
    
        # Create smaller square (18x18mm) centered on same position with 1mm offset and extrude 5mm
        result = result.faces(">Z").workplane(offset=1).rect(18, 18).extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00676218/gpt_generated.stl')
