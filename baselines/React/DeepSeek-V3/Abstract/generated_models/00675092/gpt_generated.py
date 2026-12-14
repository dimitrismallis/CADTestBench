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

        length:float = 0.75
        width:float = 0.75
        extrude:float = 0.03

        pts:List[Tuple[float, float]] = [(0,0),(0,width),(length,0)]
        triangle:cq.Workplane = cq.Workplane("ZX").polyline(pts).close().extrude(extrude)

        part:cq.Workplane = triangle

        part = part.translate((0,-extrude/2,0))

        return part

    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00675092/gpt_generated.stl')
