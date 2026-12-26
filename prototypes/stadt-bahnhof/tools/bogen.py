import sys
from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
im=[Image.open(p).convert("RGB") for p in sys.argv[4:]]
im=[i.resize((w,i.height*w//i.width)) for i in im]
h=max(i.height for i in im);r=(len(im)+cols-1)//cols
o=Image.new("RGB",(w*cols,h*r))
for k,i in enumerate(im):o.paste(i,(k%cols*w,k//cols*h))
o.save(out,quality=88)
