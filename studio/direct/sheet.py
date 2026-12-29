import sys,glob,os
from PIL import Image,ImageDraw
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); fs=[f for a in sys.argv[4:] for f in sorted(glob.glob(os.path.join(d,a)))]
w=int(1500/cols); h=w*16//9; rows=-(-len(fs)//cols); S=Image.new('RGB',(cols*w,rows*h))
for i,f in enumerate(fs):
    im=Image.open(f).resize((w-3,h-3)); ImageDraw.Draw(im).text((5,5),os.path.basename(f)[:-4],fill=(255,0,0),stroke_width=2,stroke_fill=(255,255,255)); S.paste(im,(i%cols*w,i//cols*h))
S.save(out,quality=88); print(out,S.size,len(fs))
