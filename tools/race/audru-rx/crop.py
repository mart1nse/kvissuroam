import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
im=Image.open('/tmp/rx/mosaic.jpg')
X0,Z0=-480,-320; ppm=6.4
x0,z0,x1,z1,sc=[float(a) for a in sys.argv[1:6]]; out=sys.argv[6]
c=im.crop((int((x0-X0)*ppm),int((z0-Z0)*ppm),int((x1-X0)*ppm),int((z1-Z0)*ppm)))
c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS); c.save(out,quality=88); print(c.size)
