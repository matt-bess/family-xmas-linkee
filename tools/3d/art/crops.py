import sys; sys.path.insert(0,'/home/claude/set')
import shoot,cv2,time,numpy as np
from bl import *
s=shoot.setup({},2816,40,None,dog=False)
for n,b in (('mantel',(.36,.40,.64,.66)),('window',(.64,.42,.94,.86)),('tree',(.05,.05,.35,.5))):
    s.render.use_border=True; s.render.use_crop_to_border=True
    s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b
    t=time.time(); d=shoot.grab(s,'crop.exr'); print(n,time.time()-t,d['z'].shape)
    cv2.imwrite('crop_%s.jpg'%n,shoot.look(d,(1,1,1,1),1.5))
