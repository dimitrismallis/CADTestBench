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
        # Create a centered rectangular prism with specified dimensions
        result = (
            cq.Workplane("XY")
            .rect(0.66788, 0.75)  # Create rectangle with given length and width
            .extrude(0.32847)     # Extrude to specified height
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
