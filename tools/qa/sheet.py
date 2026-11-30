import sys
from PIL import Image, ImageDraw
w=int(sys.argv[1]); tag=sys.argv[2]; sliceh=int(sys.argv[3]); per=int(sys.argv[4]); scale=float(sys.argv[5])
im=Image.open(f'{tag}_{w}.png'); H=im.size[1]
slices=[im.crop((0,y,w,min(y+sliceh,H))) for y in range(0,H,sliceh)]
n=0
for i in range(0,len(slices),per):
    grp=slices[i:i+per]
    sheet=Image.new('RGB',(per*(w+12),sliceh),'#888')
    for j,s in enumerate(grp):
        sheet.paste(s,(j*(w+12),0))
        ImageDraw.Draw(sheet).text((j*(w+12)+4,4),str((i+j)*sliceh),fill='red')
    sheet=sheet.resize((int(sheet.size[0]*scale),int(sheet.size[1]*scale)))
    sheet.save(f'sheet_{tag}_{w}_{n}.png'); n+=1
print(n)
