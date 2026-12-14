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
        # Create base rectangle (20x10mm) with filleted edges and extrude 5mm
        base = (cq.Workplane("XY")
                .rect(20, 10)
                .extrude(5)
                .edges("|Z").fillet(1))  # Fillet vertical edges
    
        # Create smaller rectangle (10x5mm) at center, cut 3mm deep, and fillet edges
        result = (base.faces(">Z").workplane()
                  .rect(10, 5)
                  .cutBlind(3)
                  .faces("<Z[1]").edges().fillet(0.5))  # Fillet inner slot edges
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997580/gpt_generated.stl')
